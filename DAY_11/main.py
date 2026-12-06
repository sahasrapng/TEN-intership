
import time
from pathlib import Path

from generate_data import generate_dataset, load_config
from scatter_analysis import create_scatter_plot
from boxplot_analysis import create_boxplots
from anova_analysis import perform_anova
from security_audit import audit_security


def main():
    start_time = time.perf_counter()

    print("=" * 45)
    print("HOSPITAL APPOINTMENT BOOKING - LEVEL 11")
    print("=" * 45)

    # Step 1: Load settings
    config = load_config()
    print("\n1. Configuration loaded successfully.")

    # Step 2: Generate dataset
    print("\n2. Generating appointment dataset...")
    data = generate_dataset()

    # Step 3: Create scatter plot
    print("\n3. Creating scatter plot...")
    create_scatter_plot(data)

    # Step 4: Create boxplots
    print("\n4. Creating boxplots...")
    create_boxplots(data)

    # Step 5: Perform ANOVA
    print("\n5. Performing ANOVA...")
    perform_anova(
        data,
        config["significance_level"]
    )

    # Step 6: Run security audit
    print("\n6. Running security audit...")
    if not audit_security():
        raise RuntimeError("Security audit detected issues.")

    # Step 7: Display execution time
    elapsed = time.perf_counter() - start_time

    print("\n" + "=" * 45)
    print("PROJECT COMPLETED SUCCESSFULLY")
    print(f"Total execution time: {elapsed:.4f} seconds")
    print("=" * 45)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"\nPROJECT FAILED: {error}")
        raise
