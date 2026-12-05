
def main():
    input_path = BASE_DIR / config["input_file"]
    output_path = BASE_DIR / config["output_file"]

    try:
        original = load_dataset(input_path)

        examine_dataset(original)

        cleaned = clean_dataset(
            original,
            config["fill_method"]
        )

        compare_standard_deviation(original, cleaned)

        save_dataset(cleaned, output_path)

        print("\nHospital dataset cleaning completed!")

    except (FileNotFoundError, ValueError, KeyError) as error:
        print(f"\nError: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
