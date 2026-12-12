import argparse
from parser import extract_text_from_pdf
from reasoner import generate_final_answer, get_relevant_sections
from tree import split_text_into_sections


def main():
    parser = argparse.ArgumentParser(description="Ask questions about a PDF document.")
    parser.add_argument("pdf_path", help="Path to the PDF file")
    args = parser.parse_args()

    text = extract_text_from_pdf(args.pdf_path)
    if not text.strip():
        raise SystemExit("No readable text was found in this PDF.")
    sections = split_text_into_sections(text)
    print(f"Loaded document and identified {len(sections)} sections.")
    print("Enter questions one by one. Press Enter on a blank line to quit.")

    while True:
        question = input("\nQuestion: ").strip()
        if not question:
            break
        relevant = get_relevant_sections(sections, question)
        answer, reasoning = generate_final_answer(relevant, question)
        print("\nANSWER")
        print(answer)
        print("\nREASONING")
        print(reasoning)


if __name__ == "__main__":
    main()
