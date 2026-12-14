"""FFmpeg progress telemetry without retaining media or printing source URLs."""
import subprocess
import time
from threading import Thread


def timed_run(args, metrics):
    points = []
    started = time.monotonic()
    with subprocess.Popen([args[0], "-progress", "pipe:2", "-stats_period", "0.5", "-nostats", *args[1:]],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,errors="replace") as proc:
        messages = []

        def monitor():
            for line in proc.stderr:
                if line.startswith("out_time_us="):
                    try:
                        position = int(line.split("=")[1])/1e6
                    except ValueError:
                        continue
                    if position>0 and (not points or position>points[-1][1]):
                        points.append((time.monotonic()-started,position))
                elif len(messages)<2000:
                    messages.append(line)

        thread = Thread(target=monitor)
        thread.start()
        output = []
        reader = Thread(target=lambda: output.append(proc.stdout.read()))
        reader.start()
        try:
            proc.wait(timeout=105)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            reader.join()
            thread.join()
            metrics.update(timing(points))
        return subprocess.CompletedProcess(args,proc.returncode,output[0],"".join(messages))


def timing(points):
    if not points:
        return {}
    first, last = points[0],points[-1]
    return dict(first_progress_s=round(first[0],2),
                progress_span_s=round(last[0]-first[0],2),
                longest_gap_s=round(max((b[0]-a[0] for a,b in zip(points,points[1:])),default=0),2))
