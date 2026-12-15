"""Extended CPU checks for the minimal unit. No product traces or model downloads."""
import json
from unittest.mock import patch

import torch
import duplex as d


@torch.no_grad()
def silence(net, voice, color):
    # Score each tick separately, including recovery after an earlier error.
    pairs = torch.tensor([(i, j) for i in range(16) for j in range(16) if i != j])
    locations = (pairs[:, None] + torch.arange(8)[None, :, None]) % 16
    output = d.rollout(net, locations, [color] + [d.SILENCE] * 7)
    target = locations[:, :, color - 1]
    correct = ((output[:, :, 0] == d.MOVE) & (output[:, :, 1] == target % 4)
               & (output[:, :, 2] == target // 4))
    if voice:
        correct &= (output[:, :, 3] == color) & (output[:, :, 4] == d.MOVE)
    return correct.sum(0).tolist()


def measure(seed, voice):
    torch.manual_seed(seed)
    net = d.Unit(voice)
    d.train(net, 400, 'cpu', voice)
    net.eval()
    result = dict(seed=seed, branch='B' if voice else 'A',
                  red=silence(net, voice, d.RED), blue=silence(net, voice, d.BLUE))
    baseline = d.behavior(net, 'cpu', voice)
    picture, encode = d.picture, net.encode

    def without_pointer(loc, pointer):
        rgb = picture(loc, pointer)
        rgb[..., 1] = 0  # Remove green from both encoder and spatial readout.
        return rgb

    def without_receipt(rgb, cue, receipt):
        return encode(rgb, cue, torch.zeros_like(receipt))

    with patch.object(d, 'picture', without_pointer):
        no_pointer = d.behavior(net, 'cpu', voice)
    with patch.object(net, 'encode', without_receipt):
        no_receipt = d.behavior(net, 'cpu', voice)
    result.update(baseline=baseline, no_pointer=no_pointer, no_receipt=no_receipt)
    return result


if __name__ == '__main__':
    torch.set_num_threads(4)
    print(json.dumps(dict(torch=torch.__version__, device='cpu', steps=400, pairs=240,
                          order=['instruction', 'vision', 'interruption'],
                          runs=[measure(seed, voice) for seed in (7, 17, 27)
                                for voice in (False, True)]), indent=2))
