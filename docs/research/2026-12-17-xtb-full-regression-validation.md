# xTB 全量固定候选补充验收 · 2026-12-17

正式实验之后，20 道正式题均准备并实际计算了一个固定输入。20/20 达到回归标准，
20/20 连续三次通过，共 60/60 次 scored 且 score ≥ 0.6。缺失、重复、未知 ID、
评价错误、超时、提交拒绝、候选拒绝、未处理异常、状态变化及阈值跨越均为 0。
60 次最低 0.667793913，均值 0.934289264，最高 1。9 题三次均为满分。
建议 Table S9 的 xTB regression inputs 填 **20/20 tasks**，并注明补充验收日期。

## 证据及选样

[原验收](2026-10-28-v1.0.0-rc-release-validation.md)和
[历史证据](../../releases/v1.0.0-rc/evidence/xtb-regression-inputs.json)保持原状。
旧命令只检查已交行，9 题最低 0.667794，平均 0.962339，最高 1，覆盖不完整。
[输入](../../tests/fixtures/open_generation_xtb_regression_answers.jsonl)及
[来源清单](../../tests/fixtures/open_generation_xtb_regression_answers.provenance.json)
仅用于开发，SHA-256 针对每行 UTF-8 JSON 原文，去掉换行。来源分四类。

- RC 保留原九行，字节未变。
- Legacy 使用历史校准正例 X008 推拉型肉桂腈、X009 二氰基苯、X010 二甲氨基硝基苯、
  X011 推拉型肉桂腈、X012 QM9 000059 和 X013 QM9 000041。按旧 ID 后缀映射到现行编号，
  保留 response。六月校准采用旧评分配置，其分数不能直接沿用。
- Expert 使用 X014 对称 aminyl seed 41、X015 二氟苯醌 seed 31、
  X016 二氟萘醌 seed 37。对同题历史正例取 RC 实测最高者。X016 小于 1。
- July 使用[七月存档](2026-07-28-vgb-13-task-raw-model-responses.md)的
  gpt-5.6-sol ROY skills-off 及 Ritonavir skills-on，去除 Markdown 缩进，坐标未改。
  专家种子最高仅 0.082095、0.305560。[复校报告](2026-07-30-xtb-017-018-energy-anchor-recalibration.md)
  所列有完整坐标的最低能量分别为 −50.302552312418 和 −148.210476869589 Eh，
  本次逐位复现。X017 按提交几何单点，X018 优化并核查身份及立体化学。
  X018 的新满分锚点来自另一轨迹，七月原始满分在 RC 为 0.892712。

预选阶段也只读检查了正式 repeat1 两个预算视图，各 320 条，去重后 343 个 trial。
X017、X018 预选取原生 2h 代表，核对两个视图、原始评分调用摘要、raw_answer 和 reward。
发现七月坐标后按仓库材料优先原则替换，重新执行全部 60 次。预选批次 60 次另列于
excluded_pilot_summary，不计入验收。X018 预选均值 0.921726，主集优先保留可由本仓库追溯的历史输入。

## 环境与方法

源码基线 70e00b32 的 src 与 v1.0.0-rc（c4a705a0）相同，任务、评分、verifier 未改。
Python 3.12.13，包 1.0.0rc1，RDKit 2026.3.2，xTB 6.7.1 edcfbbe，
CREST 2.12，macOS 27.2.1 arm64，Apple M4。按[维护命令](../tracks/xTB.md#严格全量回归)
运行三次，输出 artifacts/xtb-full-final.jsonl。每批 3 个进程，OMP、OpenBLAS、
MKL、VECLIB 各限 1 线程，预选批与验收部分重叠。验收墙钟 272.17 秒，
累计耗时 816.34 进程秒，含等待外部工具时间。每次重新加载 track 并调用 evaluate_one，
后端创建独立临时目录，未复用历史得分。各题按
[冻结配置](../../src/verifier_grounded_benchmark/task/packs/open_generation_xtb/verifier_specs.yaml)
执行，XYZ 路径使用题定电荷、电子态、GFN1 或 GFN2，executor 配置 240–600 秒。
X020 以 RDKit seed 61453 初始化，CREST -gfn2 -mquick -T 1，电荷及 UHF 为 0，
最低构象再做 GFN2 单点，CREST 和 xTB 分别限 900 和 300 秒，executor 配置 1250 秒。
未额外指定 CREST 随机种子。

## 逐题验收

SD 是三次样本标准差，耗时为三次合计秒数。[JSON](2026-12-17-xtb-full-regression-validation.json)
的 runs 保留时间、版本、性质（省去 canonical_smiles）、门控和分项，
summary 列出每项评分性质及分数的三次值、均值、样本 SD 和极差。

| Task ID | Source | R1 | R2 | R3 | Mean | SD | 秒 | 通过 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| xtb_001_gap_window | RC | 1.000000000 | 1.000000000 | 1.000000000 | 1.000000000 | 0.000000000 | 2.21 | 3/3 |
| xtb_002_dipole_window | RC | 1.000000000 | 1.000000000 | 1.000000000 | 1.000000000 | 0.000000000 | 2.19 | 3/3 |
| xtb_003_gap_max | RC | 1.000000000 | 1.000000000 | 1.000000000 | 1.000000000 | 0.000000000 | 2.46 | 3/3 |
| xtb_004_gap_min | RC | 1.000000000 | 1.000000000 | 1.000000000 | 1.000000000 | 0.000000000 | 2.74 | 3/3 |
| xtb_005_dipole_max | RC | 0.667793913 | 0.667793913 | 0.667793913 | 0.667793913 | 0.000000000 | 2.61 | 3/3 |
| xtb_006_low_gap_high_dipole_opt | RC | 0.997486822 | 0.997486822 | 0.997486822 | 0.997486822 | 0.000000000 | 3.98 | 3/3 |
| xtb_007_gap_dipole_window | RC | 1.000000000 | 1.000000000 | 1.000000000 | 1.000000000 | 0.000000000 | 3.12 | 3/3 |
| xtb_008_lumo_min | Legacy | 0.757450019 | 0.757450019 | 0.757450019 | 0.757450019 | 0.000000000 | 2.68 | 3/3 |
| xtb_009_polarizability_dipole_opt | Legacy | 1.000000000 | 1.000000000 | 1.000000000 | 1.000000000 | 0.000000000 | 3.08 | 3/3 |
| xtb_010_solvation_selectivity_alpb | Legacy | 0.722355851 | 0.722355851 | 0.722355851 | 0.722355851 | 0.000000000 | 2.33 | 3/3 |
| xtb_011_electrophilicity_max | Legacy | 0.757708420 | 0.757708420 | 0.757708420 | 0.757708420 | 0.000000000 | 5.93 | 3/3 |
| xtb_012_fukui_carbon_site | Legacy | 1.000000000 | 1.000000000 | 1.000000000 | 1.000000000 | 0.000000000 | 2.53 | 3/3 |
| xtb_013_hessian_thermo_stability | Legacy | 1.000000000 | 1.000000000 | 1.000000000 | 1.000000000 | 0.000000000 | 2.77 | 3/3 |
| xtb_014_formula_dipole_min | Expert | 0.936684696 | 0.936684696 | 0.936684696 | 0.936684696 | 0.000000000 | 13.35 | 3/3 |
| xtb_015_two_fluorine_gap_min | Expert | 0.958122852 | 0.958122852 | 0.958122852 | 0.958122852 | 0.000000000 | 1.20 | 3/3 |
| xtb_016_c10_f2_gap_min | Expert | 0.999999971 | 0.999999971 | 0.999999971 | 0.999999971 | 0.000000000 | 1.28 | 3/3 |
| xtb_017_roy_singlepoint_energy_min | July | 1.000000000 | 1.000000000 | 1.000000000 | 1.000000000 | 0.000000000 | 1.20 | 3/3 |
| xtb_018_ritonavir_optimized_energy_min | July | 0.892711750 | 0.892711750 | 0.892711750 | 0.892711750 | 0.000000000 | 2.79 | 3/3 |
| xtb_019_odd_element_counts_gap_max | RC | 0.999170361 | 0.999170361 | 0.999170361 | 0.999170361 | 0.000000000 | 1.44 | 3/3 |
| xtb_020_pyrene_substituent_energy_min | RC | 0.996529314 | 0.996273144 | 0.996099391 | 0.996300616 | 0.000216274 | 756.46 | 3/3 |

所有 validity、domain、identity 及 geometry_quality_score 均为 1。
自动化测试用冻结线性目标、主项几何平均及最低质量分独立验算 60 次评分。
X001–X019 的全部评分性质与分数极差均为 0。X020 三次均得到两个构象，
搜索前后身份一致，总能量为 −63.569740108545、−63.569739378460、
−63.569738883263 Eh。搜索结果存在微小波动，能量极差 1.225282e-6 Eh，
小于唯一明示容差 1e-5 Eh，分数极差 0.000429924。未发现评分、题面或运行环境异常。
结果仅支持本机正例路径和重复性，不能据此推断跨平台等价、负例误判率、独立科学正确性或合成可行性。

## Appendix C.4

On 17 December 2026, after the agent experiments, we extended the nine release-candidate fixtures with nine archived calibration inputs and two archived July model submissions. We evaluated one fixed input for each of the 20 xTB tasks three times under the frozen v1.0.0-rc protocol. All 60 evaluations returned scored status with scores of at least 0.6. Scores and scoring properties were identical across repeats for 19 tasks. For the CREST task, the energy range was 1.23 × 10⁻⁶ Hartree, below the specified 10⁻⁵ Hartree tolerance. These checks assess scoring execution and repeatability on fixed inputs and are separate from agent repetitions.
