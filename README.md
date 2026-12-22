# kunjika-models

Model manifest and model files for the Anaesthesia Pre-Assessment Android app.

- `models.json` is the manifest the app downloads on start
  (`https://raw.githubusercontent.com/mahme05/kunjika-models/main/models.json`).
- Model files are assets on this repo's Releases, one release per model version (`<id>-<version>`).
- The app checks every file against the `sha256` in `models.json` before using it.

## Add or update a model

1. Add an entry to `models.json` (copy an existing one). Point each file's `url` at its
   original source. Leave `sha256` as `""` and `sizeBytes` as `0` to have them filled in.
   - `role`: `streaming_asr`, `vad`, `final_asr`, `med_check`, `embedding`, `llm`
   - `engine` must be one the app supports: `sherpa_zipformer`, `sherpa_silero`,
     `sherpa_nemo_transducer`, `sherpa_medasr_ctc`, `onnx_minilm`, `litertlm`
   - `tier` (`low`/`mid`/`high`) and `minRamMb` decide which phones pick it.
   - New version of an existing model: change `version` and the source URLs.
2. Run `python3 publish.py <id>`. It downloads, hashes, uploads to a release, rewrites the
   URLs to this repo, and commits + pushes `models.json`.
3. Phones pick the change up next time the app starts with internet.

Files over 2 GB (GitHub's release-asset limit) can't be hosted here; their entries keep the
original URL (currently Gemma 4 E2B, from Hugging Face).

## Licences

Files are mirrored unchanged from their original publishers.

| Model | Licence | Source |
|---|---|---|
| sherpa-onnx streaming Zipformer en 2023-06-26 | Apache-2.0 | k2-fsa / csukuangfj |
| Silero VAD | MIT | snakers4/silero-vad via k2-fsa |
| all-MiniLM-L6-v2 | Apache-2.0 | sentence-transformers |
| Parakeet-TDT-0.6B-v2 (int8 ONNX by k2-fsa) | CC-BY-4.0, © NVIDIA, converted to ONNX/int8 | nvidia/parakeet-tdt-0.6b-v2 |
| omi-med-stt-v1 (int8 ONNX) | CC-BY-4.0, © Omi Health (fine-tune of NVIDIA Parakeet), converted to ONNX/int8 | Omi Health |
| pyannote segmentation-3.0 (int8 ONNX by k2-fsa) | MIT | pyannote/segmentation-3.0 |
| WeSpeaker CAM++ VoxCeleb LM (speaker embeddings) | Apache-2.0 (WeSpeaker); trained on VoxCeleb, CC-BY-4.0 | wenet-e2e/wespeaker via k2-fsa |
| biomedical-ner-all (DistilBERT, int8 ONNX) | Apache-2.0 | d4data/biomedical-ner-all via onnx-community |
| Whisper small / base (int8 ONNX by k2-fsa) | MIT, © OpenAI | openai/whisper |
| Gemma 4 E2B-it (not hosted here) | Apache-2.0 | Google via Hugging Face |
