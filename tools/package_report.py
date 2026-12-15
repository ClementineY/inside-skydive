"""Read a local, official arm64 ChatGPT ZIP. No extraction or execution."""
import hashlib
import plistlib
import re
import struct
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = 'ChatGPT.app/Contents/Resources/Skydive.app/Contents/'
GROUPS = {
    'media': 'video_queue_to_send_ms offer_to_data_channel_open_ms input_video_capture_ntp_ms webrtc_frame_timestamp_ns',
    'observation': 'input_frame_received_ts input_frame_enqueued_ts polling_for_input_frame_ms wait_to_inject_ms input_prepare_ms input_frame_injected_ts n_input_embeddings frame_completed_ts',
    'timing': 'capture_to_first_accepted_token_ms first_action_dispatch_ms execution_ms speech_to_first_action_ms submit_to_first_action_ms',
    'control': 'computer.commands computer.command.results computer.input.nack computer.inspect.started inspection_pending inspection_timeout',
    'continuity': 'task.activate task.finish task.dismiss memory.history.request memory.history.page memory.attachment.request memory.attachment.chunk compaction_count',
    'geometry': 'display_points_per_pixel window_frame_screen_points',
}
MESSAGES = ['Skipped command without a current display picture.',
            'Keyboard focus changed during model input.',
            'Released held input while waiting for a new display frame.',
            'Annotation changed. Check a fresh picture before clicking.',
            'Drawing sizes use picture pixels, the same units as click coordinates.',
            'Display IDs in thumbnail order (left,top,right,bottom in desktop points):',
            'Remote video exceeded the model queue.',
            'The remote supports H.264 or H.265.',
            'Input tokens reported by inference across completed frames.',
            'Skipped Skydive command: stale input context.',
            'The model has fallen too far behind the video. Disconnect and reconnect.',
            'Cannot negotiate Opus and H.264.',
            'ScreenCaptureKit could not identify Skydive to hide its windows.']

def inspect(path):
    sha = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            sha.update(chunk)
    print(path.name, sha.hexdigest())
    with ZipFile(path) as z:
        info = plistlib.loads(z.read(ROOT+'Info.plist'))
        print(*(info[k] for k in ('CFBundleIdentifier','CFBundleShortVersionString',
                                  'CFBundleVersion','LSMinimumSystemVersion')))
        data = z.read(ROOT+'MacOS/Skydive')
        print('executable', hashlib.sha256(data).hexdigest())
        print('ink', ROOT+'Resources/SubmittedInk.metallib' in z.namelist())
    # Thin, little-endian Mach-O 64. Inspect library load commands only.
    magic, cpu, _, _, count, size = struct.unpack_from('<6I',data)
    if (magic,cpu) != (0xfeedfacf,0x100000c):
        raise ValueError('expected thin arm64')
    offset = 32
    for _ in range(count):
        cmd, n, start = struct.unpack_from('<3I',data,offset)
        if n < 8 or offset+n > 32+size:
            raise ValueError('unexpected load command length')
        if cmd in (12,0x80000018,0x8000001f):
            name = data[offset+start:offset+n].split(b'\0')[0].decode().split('/')[-1]
            if name in 'ScreenCaptureKit VideoToolbox CoreAudio Metal LiveKitWebRTC AVFoundation'.split():
                print('linked',name)
        offset += n
    # Match entire printable runs. Short Swift literals may be stored differently.
    runs = set(re.findall(rb'[ -~]{4,}',data))
    for group, line in GROUPS.items():
        keys = line.split()
        missing = [k for k in keys if k.encode() not in runs]
        print(group, len(keys)-len(missing), '/', len(keys), 'missing', missing)
    print('message substrings in listed order', [m.encode() in data for m in MESSAGES])

if __name__ == '__main__':
    if len(sys.argv)<2:
        sys.exit('Pass one or more local ChatGPT arm64 zip files')
    for name in sys.argv[1:]:
        inspect(Path(name))
