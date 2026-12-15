"""Build a small, reproducible inventory of the Mac client's architecture."""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import re
import sys

from fields import MEMBER, index
from package_report import GROUPS, MESSAGES

TYPES = set("""
LocalDisplayCapture InspectionLayout Inspection Picture FrameDisplay FrameKey
PictureMode TransceiverAudioSpan ScreenVideoEncoder ExternalScreenFrame
FrameMetadata ExternalScreenEncoder EncodedFrame FrameTelemetry FrameTokenTotals
Stage CommandTiming CommandCompletionTiming SkydiveAppSession AppEventQueues
LiveTyping ReplyProgress InputGuard DesktopInput LocalCommandExecutor
TaskStateCheckpoint TaskStateSnapshot TaskStateFile TaskStateMutationAssembler
ContextWindowHistory OnboardingDockLayout MultiDisplayComposition ThumbnailBatch
SkydiveStatsig Outbound
""".split())


CONTEXTS = set("""
Skydive.AppEventQueues.Action Skydive.AppEventQueues.Write
Skydive.UserInputInterruption Skydive.UserInputInterruption.Activity
Skydive.UserInputInterruption.Observation Skydive.VirtualInputRouter.InputScope
Skydive.PhysicalInputMonitor.KeyboardTaps Skydive.PointerState.Snapshot
Skydive.CursorSample.Kind Skydive.PointerAccelerationProfile.Curve
Skydive.PrimaryHistoryRestore Skydive.PendingAppAttachments
DesktopControl.ClickPacing DesktopControl.ClickPacing.Phase
DesktopControl.CursorSpeed DesktopControl.DesktopAction DesktopControl.DesktopActionKind
DesktopControl.DesktopInput.InputScope DesktopControl.DesktopDrawing
DesktopControl.DesktopDrawing.Kind DesktopControl.DesktopDrawingOverlay
DesktopControl.DesktopDrawingOverlay.Target DesktopControl.DesktopCanvasWindows.Canvas
DesktopControl.InkTracking DesktopControl.InkMotion DesktopControl.InkPacing
DesktopControl.InkPlayback SkydiveTransceiver.HistoryAttachmentChunk
SkydiveTransceiver.HistoryAttachmentAssembler SkydiveTransceiver.HistoryItem
SkydiveTransceiver.HistoryPageRequest SkydiveTransceiver.HistoryDeferredFiles
SkydiveTransceiver.HistoryDeferredTasks SkydiveTransceiver.TaskStateMutation.CodingKeys
SkydiveTransceiver.SkydiveAppBootstrap SkydiveTransceiver.SkydiveAppBootstrap.Answer.Transport
""".split())
SIGNALS = [
    'Overlapping typing command.', 'Command before typing completed.',
    'Expected Skydive command batch ', 'batch_seq', 'review_cancelled',
    'Could not acquire keyboard focus for Secure Input:',
    'macOS did not transfer keyboard focus to Skydive.',
    'cgEventPointerLock', 'ioHIDPostEvent', 'ioHIDManager',
    'PRAGMA journal_mode=WAL', 'CREATE TABLE IF NOT EXISTS rtc_reservation',
]


MEDIA = [
    'WebRTC-ForceDtls13/Enabled/', 'WebRTC-Sctp-Snap/Enabled/',
    'WebRTC-IceHandshakeDtls/Enabled/',
    'WebRTC-ProbingScreenshareBwe/2.0,2875,80,40,-60,3/',
    'WebRTC-Pacer-PadInSilence/Enabled/',
    'WebRTC-Bwe-ProbingBehavior/min_packet_size:0/',
]


def relevant(r):
    keys = set(r['fields'])
    return (r['type'] in TYPES or r['context'] in CONTEXTS or
            r['context'].startswith('SkydiveTransceiver.SkydiveAppEvent') or
            keys in [{'native', 'virtual'}, {'elapsed', 'reviewing', 'continued'}] or
            any(set(group.split()) <= keys for group in (
                'rotation pixels bounds', 'pictureRequiredAfter acknowledgedNackTimes',
                'resumeAfter revision latest', 'requestPicture deadline dismiss',
                'pen pen7 text1', 'stroke hold lift paste', 'picture progress ink',
                'placement captureNTP text', 'queuedDuration speedMultiplier',
                'displayUUID ink', 'tool phase pictureSize')))


def schema(data):
    # Read embedded DDL as text. No database is opened and no SQL is executed.
    start = data.index(b'CREATE TABLE state (\n  singleton')
    block = data[start:data.index(b'\0', start)]
    tables = {}
    for m in re.finditer(rb'CREATE TABLE (\w+) \((.*?)\) *?(?:WITHOUT ROWID)?;', block, re.S):
        body = re.sub(rb'--[^\n]*', b'', m[2])
        columns = re.findall(rb'(?:^|,)\s*(\w+)\s+(?:INTEGER|REAL|TEXT|BLOB)\b', body)
        tables[m[1].decode()] = dict(offset=hex(start+m.start()),
                                     columns=[c.decode() for c in columns])
    return tables


def inspect(path):
    if path.suffix == '.zip':
        with ZipFile(path) as z:
            data = z.read(MEMBER)
    else:
        data = path.read_bytes()
    records = index(data)
    signatures = Counter((r['type'], tuple(r['fields'])) for r in records)
    selected = [r for r in records if relevant(r)]
    evidence = {}
    for category, labels in GROUPS.items():
        evidence[category] = {s: hex(data.find(s.encode())) for s in labels.split()
                              if s.encode() in data}
    evidence['diagnostics'] = {s: hex(data.find(s.encode())) for s in MESSAGES
                               if s.encode() in data}
    evidence['execution_and_storage'] = {
        s: hex(data.index(s.encode())) for s in SIGNALS if s.encode() in data}
    evidence['transport_and_context'] = {
        s: hex(data.index(s.encode())) for s in
        [''.join(MEDIA), 'window_index', '{"type":"audio_clear"}']
        if s.encode() in data}
    return signatures, dict(sha256=hashlib.sha256(data).hexdigest(),
                            resolved=len(records), selected=selected, schema=schema(data),
                            substring_offsets=evidence)


def compare(first, second):
    old, left = inspect(first)
    new, right = inspect(second)
    return dict(common=sum((old & new).values()), earlier_only=sum((old-new).values()),
                later_only=sum((new-old).values()), earlier=left, later=right)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Usage: python3 tools/compare.py EARLIER LATER')
    print(json.dumps(compare(Path(sys.argv[1]), Path(sys.argv[2])), indent=2))
