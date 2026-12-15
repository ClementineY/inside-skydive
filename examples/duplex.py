"""White-box full-duplex unit. No network, pretrained weights or desktop input."""
import argparse
import json
import time
import torch
from torch import nn
from torch.nn import functional as F

D, HEADS, OBS = 32, 2, 19
SILENCE, RED, BLUE, STOP, SWITCH = range(5)
WAIT, MOVE, PAD = 0, 1, 4


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.qkv = nn.Sequential(nn.LayerNorm(D), nn.Linear(D, 3 * D))
        self.out = nn.Linear(D, D)
        self.ff = nn.Sequential(nn.LayerNorm(D), nn.Linear(D, 2*D), nn.GELU(), nn.Linear(2*D, D))

    def forward(self, x, bias, past):
        b, n, _ = x.shape
        q, k, v = self.qkv(x).reshape(b, n, 3, HEADS, D//HEADS).permute(2, 0, 3, 1, 4)
        if past is not None:
            k, v = torch.cat((past[0], k), 2), torch.cat((past[1], v), 2)
        logits = (q @ k.transpose(-1, -2)) / (D//HEADS)**0.5
        z = (logits + bias).softmax(-1) @ v
        x = x + self.out(z.transpose(1, 2).reshape(b, n, D))
        return x + self.ff(x), (k, v)


class Unit(nn.Module):
    def __init__(self, voice):
        super().__init__()
        self.width = OBS + (6 if voice else 4)
        self.patch = nn.Linear(3, D)
        self.cue = nn.Embedding(5, D)
        self.receipt = nn.Embedding(3, D)  # idle, accepted, rejected
        self.slot = nn.Embedding(self.width, D)
        self.symbol = nn.Embedding(5, D)
        self.blocks = nn.ModuleList([Block(), Block()])
        self.norm = nn.LayerNorm(D)
        self.op = nn.Linear(D, 2)
        self.point = nn.Linear(D, 3)
        self.speech = nn.Linear(D, 3) if voice else None
        # Within a tick, the observation block is complete before OUT.
        i = torch.arange(8 * self.width)
        tick = i // self.width
        age = tick[:, None] - tick[None, :]
        end = torch.maximum(i, tick*self.width + OBS - 1)
        bias = (-3.0 * age).masked_fill(i[None, :] > end[:, None], -torch.inf)
        self.register_buffer('bias', bias)

    def encode(self, rgb, cue, receipt):
        patches = self.patch(rgb)
        clock = torch.zeros_like(patches[:, :, :1])
        return torch.cat((clock, self.receipt(receipt).unsqueeze(2), patches,
                          self.cue(cue).unsqueeze(2), clock), 2)

    def forward(self, x, cache=None):
        start = 0 if cache is None else cache[0][0].size(2)
        end = start + x.size(1)
        if end > self.bias.size(0):
            raise ValueError('reset the episode after eight ticks')
        x = x + self.slot(torch.arange(start, end, device=x.device) % self.width)
        new = []
        for j, block in enumerate(self.blocks):
            x, kv = block(x, self.bias[start:end, :end], None if cache is None else cache[j])
            new.append(kv)
        return self.norm(x), new

    def predict(self, h, rgb, j):
        if j == 0:
            return self.op(h)
        if j >= 3:
            return self.speech(h)
        # Score each patch from its RGB content, then marginalize over rows or columns.
        score = (self.point(h).unsqueeze(-2) * rgb).sum(-1).unflatten(-1, (4, 4))
        return score.amax(-2 if j == 1 else -1)


def picture(loc, pointer):
    # Patch means for a 64x64 image with three solid 16x16 squares.
    return F.one_hot(torch.stack((loc[..., 0], pointer, loc[..., 1]), -1), 16).float().transpose(-1, -2)


def batch(b, t, voice, device):
    cue = torch.randint(5, (b, t))
    cue[:, 0] = torch.randint(1, 3, (b,))
    active = torch.zeros(b, dtype=torch.long)
    pointer = torch.zeros_like(active)
    receipt = torch.zeros_like(active)
    frames, receipts, labels = [], [], []
    for c in cue.T:
        active = torch.where(c == SILENCE, active, torch.where(c <= BLUE, c, 0))
        red = torch.randint(16, (b,))
        blue = (red + torch.randint(1, 16, (b,))) % 16
        frames.append(picture(torch.stack((red, blue), -1), pointer))
        receipts.append(receipt)
        move = ((active > 0) & (receipt != 2)).long()
        dst = torch.where(active == RED, red, blue)
        parts = [move, torch.where(move.bool(), dst % 4, PAD),
                 torch.where(move.bool(), dst // 4, PAD)]
        if voice:
            parts += [active * move, move]
        labels.append(torch.stack(parts, -1))
        receipt = move * (1 + (torch.rand(b) < .2).long())
        pointer = torch.where(receipt == 1, dst, pointer)
    return tuple(x.to(device) for x in (torch.stack(frames, 1), cue, torch.stack(receipts, 1),
                                      torch.stack(labels, 1)))


def tokens(net, data):
    rgb, cue, receipt, labels = data
    return torch.cat((net.encode(rgb, cue, receipt), net.symbol(labels)), 2)


def train(net, steps, device, voice):
    opt = torch.optim.AdamW(net.parameters(), lr=.003)
    for _ in range(steps):
        data = batch(32, 4, voice, device)
        x = tokens(net, data)
        h = net(x.flatten(1, 2))[0].reshape_as(x)
        loss = 0
        for j, target in enumerate(data[-1].unbind(-1)):
            scores = net.predict(h[:, :, OBS+j], data[0], j)
            ce = F.cross_entropy(scores.flatten(0, 1), target.flatten(), ignore_index=PAD, reduction='sum')
            loss = loss + ce / (target != PAD).sum().clamp_min(1)
        opt.zero_grad()
        loss.backward()
        opt.step()


@torch.no_grad()
def numerical(net, device, voice):
    data = batch(4, 4, voice, device)
    x = tokens(net, data)
    full = net(x.flatten(1, 2))[0].reshape_as(x)
    alternate = tokens(net, batch(4, 4, voice, device))
    # Prefill the whole observation, then append OUT and each forced symbol.
    cache, pieces = None, []
    for tick in x.unbind(1):
        for piece in [tick[:, :OBS], *tick[:, OBS:].split(1, 1)]:
            h, cache = net(piece, cache)
            pieces.append(h)
    replay = torch.cat(pieces, 1).reshape_as(x)
    def scores(h):
        return torch.cat([net.predict(h[:, :, OBS+j], data[0], j)
                          for j in range(net.width-OBS-1)], -1)
    ref = scores(full)
    errors = []
    for cut in range(1, x.size(1)):
        changed = torch.cat((x[:, :cut], alternate[:, cut:]), 1)
        other = net(changed.flatten(1, 2))[0].reshape_as(x)
        errors.append((scores(other)[:, :cut] - ref[:, :cut]).abs().max())
    # Changing the symbol to be predicted and its suffix must not change its logits.
    for j in range(net.width - OBS - 1):
        changed = x.clone()
        changed[:, -1, OBS+j+1:] += 1.75 * net.symbol.weight[0]
        other = net(changed.flatten(1, 2))[0].reshape_as(x)
        def last_logits(y):
            return net.predict(y[:, -1, OBS+j], data[0][:, -1], j)
        errors.append((last_logits(other) - last_logits(full)).abs().max())
    return torch.stack(errors).max().item(), (scores(replay) - ref).abs().max().item()


@torch.no_grad()
def rollout(net, locations, cues, reject_at=None):
    b = locations.size(0)
    pointer = torch.zeros(b, dtype=torch.long, device=locations.device)
    receipt, cache, history = pointer, None, []
    for t, c in enumerate(cues):
        rgb = picture(locations[:, t], pointer)
        cue = torch.full_like(pointer, c)
        obs = net.encode(rgb[:, None], cue[:, None], receipt[:, None])[:, 0]
        h, cache = net(obs, cache)
        emitted = []
        for j in range(net.width-OBS-1):
            val = net.predict(h[:, -1], rgb, j).argmax(-1)
            if j in (1, 2):
                val = torch.where(emitted[0].bool(), val, PAD)
            emitted.append(val)
            h, cache = net(net.symbol(val[:, None]), cache)
        move, x, y = emitted[:3]
        receipt = move * (2 if t == reject_at else 1)
        pointer = torch.where(receipt == 1, 4*y + x, pointer)
        history.append(torch.stack(emitted, -1))
    return torch.stack(history, 1)


@torch.no_grad()
def behavior(net, device, voice):
    # All 240 ordered, distinct target pairs. Both targets move between ticks.
    pairs = torch.tensor([(i, j) for i in range(16) for j in range(16) if i != j])
    loc = ((pairs[:, None] + torch.arange(5)[None, :, None]) % 16).to(device)

    def check(scene, cues, expected, reject=None):
        got = rollout(net, scene, cues, reject)
        valid = []
        for t, color in enumerate(expected):
            dst = scene[:, t, color-1] if color else None
            required = [int(bool(color)), dst % 4 if color else PAD, dst // 4 if color else PAD]
            if voice:
                required += [color, int(bool(color))]
            valid.extend(got[:, t, j] == v for j, v in enumerate(required))
        return torch.stack(valid).all(0)

    red = check(loc, [RED, SWITCH, RED], [RED, WAIT, RED])
    blue = check(loc, [RED, SWITCH, BLUE], [RED, WAIT, BLUE])
    swapped = loc.clone()
    swapped[:, 2] = swapped[:, 2].flip(-1)
    visual = check(swapped, [RED, SWITCH, RED], [RED, WAIT, RED])
    cues = [RED, SILENCE, SILENCE, BLUE, STOP]
    interrupted = check(loc, cues, [RED, RED, WAIT, BLUE, WAIT], 1)
    accepted = check(loc, cues, [RED, RED, RED, BLUE, WAIT])
    return [int(m.sum()) for m in (red & blue, red & visual, interrupted & accepted)]


def run(args, voice):
    torch.manual_seed(args.seed)
    net = Unit(voice).to(args.device)
    start = time.perf_counter()
    train(net, args.steps, args.device, voice)
    net.eval()
    torch.manual_seed(args.seed + 1)
    leak, drift = numerical(net, args.device, voice)
    counts = behavior(net, args.device, voice)
    passed = leak < 1e-6 and drift < 1e-5 and counts == [240]*3
    return dict(branch='B' if voice else 'A', parameters=sum(p.numel() for p in net.parameters()),
                future_max=leak, cache_max=drift, instruction_pairs=counts[0],
                visual_pairs=counts[1], interruption_pairs=counts[2], total_pairs=240,
                passed=passed, seconds=round(time.perf_counter()-start, 2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--device', default='cpu', choices=['cpu', 'mps', 'cuda'])
    parser.add_argument('--steps', type=int, default=400)
    parser.add_argument('--seed', type=int, default=7)
    args = parser.parse_args()
    if args.steps < 0:
        parser.error('steps must be nonnegative')
    torch.set_num_threads(4)
    results = [run(args, voice) for voice in (False, True)]
    print(json.dumps(dict(torch=torch.__version__, **vars(args), results=results), indent=2))
    if not all(r['passed'] for r in results):
        raise SystemExit(1)
