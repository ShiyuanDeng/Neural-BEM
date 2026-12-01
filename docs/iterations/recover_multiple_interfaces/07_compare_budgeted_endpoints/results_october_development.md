# October SingleTX development inference

On 1 December 2026 the released 5%-trained N=1 network produced all 32 requested permittivity maps. Both conditions used the same checkpoint, settings and 16 case IDs. Each stored observation matched its activity 06 SHA-256. All 32 saved maps passed the identity, hash, shape and finiteness checks. Accuracy is for the independent development scoring pass. [Frozen plan](plan_october_development.md)

| Development input | Maps | Failures | Median s/case | Total case time, s | Shared setup, s | Peak process RSS, GiB |
|---|---:|---:|---:|---:|---:|---:|
| Clean | 16 | 0 | 0.112 | 1.876 | 0.091 | 0.515 |
| Stored 5% noise | 16 | 0 | 0.111 | 1.891 | 0.060 | 0.507 |

## Checkpoint and retrieval

The 3 October checkout is `772d6eb81269353d7396c85fefa8c0a6d5091477`. The CYLINDER test recipe explicitly selects `runs/2d_noise05_N1/last.pt`. The authors list the same weights under manifest recipe `mnist_noise05_N1` because training combined CYLINDER and MNIST. The source experiment is `cylinder_MNIST_noise05_grid64_epsilon_ch0`, epoch 200, original file `model_200.pth`. October predicts relative permittivity directly. The April release predicts currents. [Authors' cylinder configuration](https://github.com/gomenei/SingleTX-EISP/blob/772d6eb81269353d7396c85fefa8c0a6d5091477/config/cylinder_noise05_N1.yaml)

Claude's first request received a 2,460-byte Google Drive confirmation page. The confirmed request returned the 78,685,444-byte archive. The cached archive matches Drive's response length and CRC32C. Its selected member is byte-identical to the extracted checkpoint and matches the authors' SHA-256. This run reused those local files with zero new model downloads. [Authors' model folder](https://drive.google.com/drive/folders/1HwvEvqjJetX2mjDMkzSn7sKtP6ruLupA?usp=sharing) · [Package](https://drive.google.com/file/d/1b6QHOsn7EUg-X01pTMkEX0brAg5ztIcG/view) · [Retrieval receipt and source hashes](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/october/retrieval.json)

| Artifact | SHA-256 |
|---|---|
| Model package | `6da112893aca4b71bbefc24eafd626efe3a726fe28494b3c904d1cf15b8c1cef` |
| Authors' packaged manifest | `b35b67486b50da88877740710bef0e4e323c608660e7d07e766398269d33ab40` |
| Selected checkpoint | `ddee4482f057e9cf41ea6c17fd171915b7e02413a2aacc5d7c69645d181e96c5` |

## Matched inputs and output maps

Each input supplied transmitter 0 at 0.4 GHz. The adapter used the 32 real receiver values followed by the 32 imaginary values at unit scale, and encoded the input's x/y coordinates at ten Fourier levels. It disabled fresh noise, loaded the weights strictly, and called the authors' evaluation-mode prediction routine. It reshaped the 4,096 outputs in column-major order on the neutral grid, with x increasing across columns and y decreasing down rows. The forward path consumed the stored observation and its grid only. [Adapter](../../../../experiments/single_view_development_baselines/october.py) · [Authors' field layout](https://github.com/gomenei/SingleTX-EISP/blob/772d6eb81269353d7396c85fefa8c0a6d5091477/dataset.py) · [Authors' prediction routine](https://github.com/gomenei/SingleTX-EISP/blob/772d6eb81269353d7396c85fefa8c0a6d5091477/engine.py)

The adapter was frozen at `a37bb61efc6636496dfb58af05a3430938e4ffa0`. Both cohorts used Python 3.10.8, PyTorch 2.4.1+cu118 on CPU, float32, one thread and one forward pass per case. Timing includes the observation read, hash check, feature construction and prediction. Shared setup excludes interpreter startup. The released linear output is unclipped. Its observed range was 0.98696–1.50558 on clean inputs and 0.98800–1.49642 on noisy inputs.

Each condition directory contains one `<case_id>.npz` per observation and a manifest with the matching input hash, output file hash, map hash, time and stop reason. Both conditions used settings SHA-256 `0a57f5bde738b0dfa1a5763ab64ef398256fcf65b71af22d9899a432a8d8f069`. [Clean manifest](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/october/development/manifest.json) · [5% noise manifest](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/october/development_noise05/manifest.json)
