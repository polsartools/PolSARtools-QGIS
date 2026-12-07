# polsar_tools/utils/utils.py

_last_percentage = None


def progress_callback(p):
    """Report progress to the plugin once per whole percent.

    polsartools calls this after every processed block (512 x 512 pixels by
    default), so a large scene sends the same percentage many times. The
    plugin parses each line and repaints its progress bar and log, so
    repeated values only cost time. Output for each new value is unchanged.
    """
    global _last_percentage
    percentage = int(p * 100)
    if percentage == _last_percentage:
        return
    _last_percentage = percentage
    print(f"progress: {percentage}%", flush=True)
    if percentage == 100:
        print("Writing files...", flush=True)
