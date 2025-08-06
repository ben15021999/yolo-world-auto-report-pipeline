from modules import parser, video
import yaml


def main():
    # Load config
    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)

    # Step 1: Parse and clean transcript
    transcript = parser.load_transcript(config["paths"]["transcript"])
    sentences = parser.process_sentences(transcript)
    # print(sentences)

    # Step 2: For each sentence → extract noun phrases and video frames
    results = []
    for item in sentences:
        noun_phrases = parser.extract_phrases(item["text"])
        # print(noun_phrases)
        frames = video.extract_frames_between(
            config["paths"]["video"],
            item["start"], item["end"],
            fps=config["video"]["fps"]
        )
        print(len(frames))

if __name__ == "__main__":
    main()
