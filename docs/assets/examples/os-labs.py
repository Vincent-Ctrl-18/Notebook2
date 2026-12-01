"""Three small operating-systems observations with only the standard library."""
import argparse
import os
import subprocess
import sys
from tempfile import TemporaryFile
from threading import Event, Thread


def observe_process():
    value = 7
    child_code = 'import os; value = 99; print(f"child PID={os.getpid()}, value={value}")'
    print(f"parent PID={os.getpid()}, value={value}")
    child_output = subprocess.check_output([sys.executable, "-c", child_code], text=True)
    print(child_output.rstrip())
    print(f"parent value after child exits: {value}")


def observe_thread():
    start_work = Event()
    results = []

    def worker():
        start_work.wait()
        results.append(2 * 7)

    work = Thread(target=worker)
    work.start()
    print(f"before Event.set(): {results}")
    start_work.set()
    work.join()
    print(f"after Thread.join(): {results}")


def observe_file():
    with TemporaryFile(mode="w+b") as stream:
        stream.write(b"ABCDE")
        stream.seek(0)
        while True:
            data = stream.read(3)
            print(f"data={data!r}, bytes={len(data)}, offset={stream.tell()}")
            if not data:
                break


if __name__ == "__main__":
    experiments = {
        "process": observe_process,
        "thread": observe_thread,
        "file": observe_file,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiment", choices=experiments)
    args = parser.parse_args()
    experiments[args.experiment]()
