# Changelog

## [0.2.2](https://github.com/aminnausin/transcribe-mediaserver/compare/v0.2.1...v0.2.2) (2027-01-01)


### Bug Fixes

* **docker:** add healthcheck to CPU and GPU images ([87a2744](https://github.com/aminnausin/transcribe-mediaserver/commit/87a2744354e036ade5426db9aa1a1c5f3a4ed35f))

## [0.2.1](https://github.com/aminnausin/transcribe-mediaserver/compare/v0.2.0...v0.2.1) (2026-12-31)


### Bug Fixes

* **ci:** support manual tag rebuilds and guard latest tag ([e52c112](https://github.com/aminnausin/transcribe-mediaserver/commit/e52c1125c3ebb724d3647ef00cf93ded20c458ee))
* publish initial docker images ([33869fb](https://github.com/aminnausin/transcribe-mediaserver/commit/33869fb2589e173ab926a4527d87553888156626))

## [0.2.0](https://github.com/aminnausin/transcribe-mediaserver/compare/v0.1.0...v0.2.0) (2026-12-31)


### Features

* add auto-release ci ([965f129](https://github.com/aminnausin/transcribe-mediaserver/commit/965f12984d8fad028d9ed1a90137729572ea1cd1))
* add powershell start command that loads venv and runs the server ([424c6d3](https://github.com/aminnausin/transcribe-mediaserver/commit/424c6d3f39a52036a208e788a2ed91ea3a4d6f83))
* add status endpoint describing the transcription device ([65afb57](https://github.com/aminnausin/transcribe-mediaserver/commit/65afb578ba8e3901642d830de11f2409819527cc))
* add testing workflow ([1668efb](https://github.com/aminnausin/transcribe-mediaserver/commit/1668efb48bf01839d3760a5cc57674052767227c))
* add tests ([8118d48](https://github.com/aminnausin/transcribe-mediaserver/commit/8118d48aeb3c9b0edefa4166d04362e681c9d9c3))
* auto detect processing device ([b765421](https://github.com/aminnausin/transcribe-mediaserver/commit/b76542163efc65c1baf383e79b1bd9f2c84954ac))
* gpu docker image ([c40bed2](https://github.com/aminnausin/transcribe-mediaserver/commit/c40bed215b11ae97c673e941e3798e67d9fed5ee))
* initial commit ([e3946c3](https://github.com/aminnausin/transcribe-mediaserver/commit/e3946c322afc9beef1c8544a305761131f491db4))
* load and unload whisper models with fastapi lifecycle ([c66e432](https://github.com/aminnausin/transcribe-mediaserver/commit/c66e432562273325bcf765b692a1b477ddc7e612))
* proper docker builds ([8130ef4](https://github.com/aminnausin/transcribe-mediaserver/commit/8130ef45bcdc7809ec90a580ecb437a4545ae6c0))
* redis based worker for automatic transcription (half baked) ([e9c247d](https://github.com/aminnausin/transcribe-mediaserver/commit/e9c247dfd7bf85220e96e456a76a1576f0e47141))
* separate auto shutdown and activity tracker with option to disable ([f877c38](https://github.com/aminnausin/transcribe-mediaserver/commit/f877c38d3c4c813025df9a6d9cd131e69758f088))
* splt transcription from api ([e97ebff](https://github.com/aminnausin/transcribe-mediaserver/commit/e97ebff5b5f9d2907a74f810b9dd28913b4f9996))
* transcriber ui ([5d929e5](https://github.com/aminnausin/transcribe-mediaserver/commit/5d929e5c1e06e69682178779f6997a8a81b70833))
* working transcriber api ([3304aa1](https://github.com/aminnausin/transcribe-mediaserver/commit/3304aa1c472fe0b65310c5377b4a24942f9ddcb5))


### Bug Fixes

* add a request start time fallback to transcribe file if it is empty ([0b39df9](https://github.com/aminnausin/transcribe-mediaserver/commit/0b39df90e65e111e6cde81474f1905626d8f5427))
* auto device detection breaks docker image ([2e3d9a3](https://github.com/aminnausin/transcribe-mediaserver/commit/2e3d9a3accf59557cb60c5f3dd870a056fd1c001))
* changed docker ignore line for /app/cuda so that it doesn't ignore the rest of /app ([bb6fe15](https://github.com/aminnausin/transcribe-mediaserver/commit/bb6fe153533300298489ec7221d86b50040733e9))
* circular dependancy ([89a23e8](https://github.com/aminnausin/transcribe-mediaserver/commit/89a23e8639643e95c93512852c1b07bf8ae3616d))
* downgrade to cuda 12.6.3 for compatibility ([d29e8f7](https://github.com/aminnausin/transcribe-mediaserver/commit/d29e8f7be4c4ca62c847cf1f340d3f0e3f7219b9))
* make gpu dockerfile use gpu requirements file ([acf7db9](https://github.com/aminnausin/transcribe-mediaserver/commit/acf7db908877b3930ebc4f15b82b626ad27546df))
* time out check continues during inference, allowing shutdown in the middle of a request ([007de54](https://github.com/aminnausin/transcribe-mediaserver/commit/007de543febca84bceb7969060e44398ed93c4ed))


### Dependencies

* replace httpx with httpx2 ([3fc3a66](https://github.com/aminnausin/transcribe-mediaserver/commit/3fc3a661acbab54583cfd4a032f23db2452a3581))
