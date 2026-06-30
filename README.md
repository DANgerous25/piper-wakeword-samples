# Piper Wake-Word Sample Generator

Generate synthetic, accent-diverse WAV samples for custom wake-word training.

This project is intended to help create extra positive samples for wake-word trainers, especially when you want a wake word to work across different accents, genders, and speaking styles.

It was inspired by work with [Tater](https://github.com/TaterTotterson/Tater) and TaterTotterson's excellent ESPHome voice-satellite ecosystem. Tater is a local-first AI platform with ESPHome voice satellite support, including devices such as Satellite1 and Voice PE. This helper is not part of Tater, but the generated WAV folders can be adapted for use with Tater/TaterTotterson-style wake-word training workflows that accept personal or positive sample WAVs.

## What this does

- Lists available Piper voices from `rhasspy/piper-voices`.
- Downloads selected Piper voice models from Hugging Face.
- Generates multiple WAV samples for one or more wake phrases.
- Varies Piper synthesis parameters slightly per sample.
- Converts output to 16 kHz mono WAV, a common wake-word training format.
- Splits samples into phrase-specific folders so each wake word can be trained separately.

## What this does not do

- It does not train a model.
- It does not include any personal voice data.
- It does not include any private wake words.
- It does not modify Tater or ESPHome firmware.

## Why use it

If you train only on one person's voice, a wake word can become speaker-specific. Adding synthetic examples from several voices can improve robustness.

Good sample diversity usually means:

- male and female voices
- accents matching the household/crew/users
- a few speaking speeds
- a few synthesis variations
- real recorded samples as well, if available

Synthetic samples should complement real recordings, not replace them entirely.

## Setup

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Install `ffmpeg` using your OS package manager:

```bash
# Debian/Ubuntu
sudo apt-get install ffmpeg

# macOS with Homebrew
brew install ffmpeg
```

The `piper` command is provided by the `piper-tts` Python package in `requirements.txt`.

## List voices

```bash
python piper_wake_samples.py --list en_GB
python piper_wake_samples.py --list en_US
python piper_wake_samples.py --list en_AU
python piper_wake_samples.py --list female
```

The voice list comes from:

```text
https://huggingface.co/rhasspy/piper-voices
```

## Generate samples

Generic example using a non-personal wake phrase:

```bash
python piper_wake_samples.py \
  --voice en_GB-alan-medium \
  --voice en_GB-cori-medium \
  --phrase "hello computer" \
  --phrase "okay computer" \
  --count 100 \
  --out personal_samples
```

This creates:

```text
personal_samples/hello_computer/*.wav
personal_samples/okay_computer/*.wav
```

Use the folder for the matching wake word only:

- train `hello_computer` with `personal_samples/hello_computer`
- train `okay_computer` with `personal_samples/okay_computer`

Do not mix different phrase folders into the same wake-word training run.

## Using with a Tater-style trainer

In Tater/TaterTotterson-style workflows, use these WAVs as extra personal or positive samples for the matching wake phrase.

A typical process is:

1. Generate phrase-specific folders with this tool.
2. Open your wake-word trainer.
3. Select the wake word you are training.
4. Add/upload/copy the matching WAV folder as personal/positive samples.
5. If the trainer supports source weighting, weight these samples slightly above generic generated samples.
6. Train the wake word.
7. Repeat separately for any second wake phrase.

Example weighting that worked well in one setup:

```text
personal/accent samples: 3.0
generic generated samples: 2.0
```

Adjust for your trainer and dataset.

## Voice selection guidance

Pick voices that match the users you care about. For example:

```bash
python piper_wake_samples.py --list en_GB
python piper_wake_samples.py --list en_US
python piper_wake_samples.py --list en_AU
```

For a household, boat, or shared space, prefer a mix rather than one perfect voice:

- one male voice
- one female voice
- one or two accent variants
- 50-200 samples per phrase per voice

## Output format

All generated files are converted to:

```text
16-bit PCM WAV
16 kHz
mono
```

## Notes

- Piper voices vary in quality. Listen to a few generated samples before committing to a large run.
- Keep phrases short and exactly matching the wake phrase.
- Real recordings from the final device environment are still valuable.
- If the wake word must work through a specific enclosure/microphone, add real samples captured through that hardware when possible.

## License

MIT
