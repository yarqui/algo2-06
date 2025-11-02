import json
import time
from datasketch import HyperLogLogPlusPlus


def process_log_file(filepath):
    """
    Reads a log file, parsing each line as JSON and extracting the 'remote_addr'.

    Args:
        filepath (str): The path to the log file.

    Returns:
        list: A list of IP addresses.
    """
    ip_addresses = []
    with open(filepath, "r") as f:
        for line in f:
            try:
                log_entry = json.loads(line)
                if "remote_addr" in log_entry:
                    ip_addresses.append(log_entry["remote_addr"])
            except json.JSONDecodeError:
                continue
    return ip_addresses


def exact_count(ip_addresses):
    """
    Calculates the exact number of unique IP addresses using a set.

    Args:
        ip_addresses (list): A list of IP addresses.

    Returns:
        int: The number of unique IP addresses.
    """
    return len(set(ip_addresses))


def approximate_count(ip_addresses):
    """
    Estimates the number of unique IP addresses using HyperLogLog++.

    Args:
        ip_addresses (list): A list of IP addresses.

    Returns:
        int: The estimated number of unique IP addresses.
    """
    hll = HyperLogLogPlusPlus(p=12)
    for ip in ip_addresses:
        hll.update(ip.encode("utf8"))
    return hll.count()


if __name__ == "__main__":
    log_file = "lms-stage-access.log"

    ip_addresses = process_log_file(log_file)

    start_time_exact = time.time()
    unique_ips_exact = exact_count(ip_addresses)
    end_time_exact = time.time()
    time_exact = end_time_exact - start_time_exact

    start_time_approx = time.time()
    unique_ips_approx = approximate_count(ip_addresses)
    end_time_approx = time.time()
    time_approx = end_time_approx - start_time_approx

    print("Comparison results:")
    print(f"{'':<25} {'The exact count':<20} {'HyperLogLog':<20}")
    print(
        f"{'Unique elements':<25} {unique_ips_exact:<20.1f} {unique_ips_approx:<20.1f}"
    )
    print(f"{'Execution time (sec.)':<25} {time_exact:<20.2f} {time_approx:<20.2f}")
