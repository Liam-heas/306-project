
import random
import time
import csv
import multiprocessing

from Baseline import longest_cubic_subsequence as baseline_algorithm
from FasterAlgo import longest_cubic_subsequence as faster_algorithm


input_sizes = [15, 30, 45, 60]
repetitions = 3
time_limit = 30
alphabet = "ABCDEF"


# Generate different types of input sequences
def generate_sequence(n, input_type):

    if input_type == "Random":
        return "".join(random.choices(alphabet, k=n))

    elif input_type == "Repetitive":
        return ("ABC" * ((n + 2) // 3))[:n]

    elif input_type == "Existing cubic pattern":
        # Use a block repeated exactly three times.
        block_length = n // 3
        block = ("ABCDEF" * ((block_length + 5) // 6))[:block_length]
        return block * 3

    return ""


# Run an algorithm and return its execution time and solution length
def worker(algorithm, sequence, queue):
    try:
        start = time.perf_counter()
        result = algorithm(sequence)
        end = time.perf_counter()

        if isinstance(result, tuple):
            block = result[0]
        else:
            block = result

        queue.put(("OK", end - start, len(block)))

    except Exception as error:
        queue.put(("ERROR", str(error), None))


# Run an algorithm with a time limit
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

    input_types = [
        "Random",
        "Repetitive",
        "Existing cubic pattern"
    ]

    results = []

    for input_type in input_types:

        print(f"\nTesting input type: {input_type}")

        for n in input_sizes:

            # Existing cubic patterns must have a length divisible by 3.
            baseline_times = []
            faster_times = []

            for test in range(repetitions):

                sequence = generate_sequence(n, input_type)

                status_b, time_b, block_b = measure_time(
                    baseline_algorithm, sequence
                )

                status_f, time_f, block_f = measure_time(
                    faster_algorithm, sequence
                )

                if status_b == "OK":
                    baseline_times.append(time_b)

                if status_f == "OK":
                    faster_times.append(time_f)

                if status_b == "OK" and status_f == "OK":
                    if block_b != block_f:
                        print(
                            f"Warning: different solution lengths "
                            f"for {input_type}, n={n}: "
                            f"Baseline={block_b}, Faster={block_f}"
                        )

            avg_baseline = (
                sum(baseline_times) / len(baseline_times)
                if baseline_times else None
            )

            avg_faster = (
                sum(faster_times) / len(faster_times)
                if faster_times else None
            )

            results.append([
                input_type,
                n,
                avg_baseline,
                avg_faster,
                len(baseline_times),
                len(faster_times)
            ])

            print(f"  Input length: {n}")
            print(f"  Baseline average: {avg_baseline}")
            print(f"  Faster average: {avg_faster}")

    # Save results to a CSV file
    with open("benchmark_types_results.csv", "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Input type",
            "Input length",
            "Baseline time (s)",
            "Faster time (s)",
            "Baseline successful tests",
            "Faster successful tests"
        ])

        writer.writerows(results)

    print("\nAll tests finished.")
    print("Results saved to benchmark_types_results.csv")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
