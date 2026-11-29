
import random
import time
import csv
import multiprocessing

from Baseline import longest_cubic_subsequence as baseline_algorithm
from FasterAlgo import longest_cubic_subsequence as faster_algorithm


# Input sizes to test
input_sizes = [10, 15, 20, 25, 30, 35, 40, 45, 50]

# Characters used to generate random sequences
alphabet = "ABCDEF"

# Number of repetitions
repetitions = 3

# Maximum time allowed for one test
time_limit = 30


def generate_sequence(n):
    return "".join(random.choices(alphabet, k=n))


# Runs one algorithm and measures its execution time.
def worker(algorithm, sequence, queue):

    try:
        start = time.perf_counter()

        result = algorithm(sequence)

        end = time.perf_counter()

        # Baseline returns (block, cubic).
        # Faster algorithm returns only block.
        if isinstance(result, tuple):
            block = result[0]
        else:
            block = result

        queue.put(("OK", end - start, len(block)))

    except Exception as error:
        queue.put(("ERROR", str(error), 0))


# Runs an algorithm with a time limit.
def measure_time(algorithm, sequence):

    queue = multiprocessing.Queue()

    process = multiprocessing.Process(
        target=worker,
        args=(algorithm, sequence, queue)
    )

    process.start()
    process.join(time_limit)

    if process.is_alive():

        process.terminate()
        process.join()

        queue.close()

        return "TIMEOUT", None, None

    try:
        result = queue.get(timeout=2)
    except Exception:
        result = ("ERROR", "No result returned", None)

    queue.close()

    return result


def main():

    random.seed(42)

    results = []

    for n in input_sizes:

        print(f"\nTesting input length: {n}")

        baseline_times = []
        faster_times = []

        for test in range(repetitions):

            sequence = generate_sequence(n)

            # Test baseline
            status_b, time_b, block_b = measure_time(
                baseline_algorithm, sequence
            )

            # Test faster algorithm
            status_f, time_f, block_f = measure_time(
                faster_algorithm, sequence
            )

            if status_b == "OK":
                baseline_times.append(time_b)
                print(f"  Baseline: {time_b:.6f} seconds")
            else:
                print(f"  Baseline: {status_b} ({time_b})")

            if status_f == "OK":
                faster_times.append(time_f)
                print(f"  Faster:   {time_f:.6f} seconds")
            else:
                print(f"  Faster:   {status_f} ({time_f})")

            # Check that both algorithms find the same
            # maximum cubic subsequence length.
            if status_b == "OK" and status_f == "OK":

                if block_b != block_f:
                    print(
                        "  Note: Different blocks returned. "
                        "Comparing lengths instead."
                    )

                if block_b != block_f and block_b is not None:
                    if len(block_b) != block_f:
                        print("  WARNING: Different solution lengths!")

        # Calculate average times
        avg_baseline = (
            sum(baseline_times) / len(baseline_times)
            if baseline_times else None
        )

        avg_faster = (
            sum(faster_times) / len(faster_times)
            if faster_times else None
        )

        results.append([
            n,
            avg_baseline,
            avg_faster,
            len(baseline_times),
            len(faster_times)
        ])

        print(f"  Average baseline: {avg_baseline}")
        print(f"  Average faster:   {avg_faster}")

    # Save results to CSV
    with open("benchmark_results.csv", "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Input length",
            "Baseline average time (s)",
            "Faster average time (s)",
            "Baseline successful tests",
            "Faster successful tests"
        ])

        writer.writerows(results)

    print("\nAll tests finished.")
    print("Results saved to benchmark_results.csv")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()

