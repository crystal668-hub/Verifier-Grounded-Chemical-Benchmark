# xTB 题目设计与实现同步

Canonical track name: `open_generation_xtb`. Task IDs: `xtb_NNN_description`.


更新日期：2026-12-17

## 1. Track 边界与答案格式

xTB track 包含两类 open-generation 任务，具体格式由每题 `answer_schema` 决定：

- direct-XYZ：提交全氢显式的 fenced XYZ；候选坐标是答案的一部分。
- SMILES-to-conformer：提交单个 SMILES；verifier 生成初始几何并执行冻结的 CREST/xTB workflow。

因此“xTB track 只接受 XYZ”不再是 track 不变量。正式资源位于 `src/verifier_grounded_benchmark/task/packs/open_generation_xtb/`，当前只有任务 020 使用 SMILES，其余任务使用 XYZ。

direct-XYZ 基线 domain 要求单连通分子、有限 Angstrom 坐标，并按任务验证元素、原子数、电子态和结构限制。任务 019 进一步要求中性闭壳层、全氢显式、至少 7 个重原子、至少 3 种非氢元素，且每种实际出现的非氢元素计数均为奇数。

## 2. 当前任务

- 正式题目：20。
- verifier specs：15。
- 001-013 使用 `relaxation_energy` geometry quality gate；014-020 严格按各题公开约束，不额外应用该乘子。

| task_id | 主目标 | 输入/特殊协议 |
|---|---|---|
| `xtb_001_gap_window` | gap window | XYZ |
| `xtb_002_dipole_window` | dipole window | XYZ |
| `xtb_003_gap_max` | maximize gap | XYZ |
| `xtb_004_gap_min` | minimize gap | XYZ |
| `xtb_005_dipole_max` | maximize dipole | XYZ |
| `xtb_006_low_gap_high_dipole_opt` | gap + dipole | XYZ |
| `xtb_007_gap_dipole_window` | gap + dipole windows | XYZ |
| `xtb_008_lumo_min` | minimize LUMO | XYZ |
| `xtb_009_polarizability_dipole_opt` | polarizability + dipole | XYZ |
| `xtb_010_solvation_selectivity_alpb` | ALPB selectivity | XYZ |
| `xtb_011_electrophilicity_max` | electrophilicity | XYZ |
| `xtb_012_fukui_carbon_site` | carbon Fukui response | XYZ |
| `xtb_013_hessian_thermo_stability` | maximize entropy, zero-imaginary-frequency hard constraint | XYZ |
| `xtb_014_formula_dipole_min` | exact-formula dipole | XYZ, neutral doublet |
| `xtb_015_two_fluorine_gap_min` | minimize gap | XYZ, exact F count |
| `xtb_016_c10_f2_gap_min` | minimize gap | XYZ, `C10F2` domain |
| `xtb_017_roy_singlepoint_energy_min` | ROY single-point energy | XYZ, graph identity |
| `xtb_018_ritonavir_optimized_energy_min` | Ritonavir optimized energy | XYZ, graph/stereo identity |
| `xtb_019_odd_element_counts_gap_max` | maximize gap | XYZ, odd element counts, dipole `<2 D` |
| `xtb_020_pyrene_substituent_energy_min` | minimize total energy | SMILES, CREST ensemble + xTB single-point |

## 3. 新增专家协议

### 3.1 Joint dipole/gap

`xtb_odd_element_gap_dipole_gfn2_v1` 对任务 019 只运行一次 GFN2-xTB optimization，并从同一份收敛 evidence 解析 dipole 和 orbital-energy HOMO-LUMO gap。dipole `>=2 D` 触发 `hard_constraint_failed`；只有硬门通过才用 gap 评分。xTB 缺失、超时或未收敛属于环境/工具故障。

冻结锚点为 `B=3.6 eV`、`T=11.9 eV`。这里的 gap 是 GFN2-xTB 轨道能级差，不是实验 optical gap 或高精度 ab initio band gap。

### 3.2 CREST pyrene energy

`xtb_pyrene_crest_energy_v1` 接收 SMILES，并验证候选相对冻结 pyrene reference 的精确 graph delta：16 个 scaffold carbon 与 bond graph 不变，三个不同原 C-H 位点分别连接一个 nitro、amino、carboxyl，且无额外原子或键。初始 ETKDGv3 几何和 CREST ensemble 最低成员都必须通过 identity check。

冻结环境为 RDKit 2026.3.2、CREST 2.12、xTB 6.7.1、GFN2-xTB、`charge=0`、`uhf=0`、单线程、`-mquick`，seed `61453`。最低 ensemble member 再运行 xTB single-point；冻结锚点为 `T=-63.56975 Eh`、`B=-63.5669 Eh`，同一候选重复运行的绝对能量容差为 `1.0e-5 Eh`。该容差只用于可复现性审计，不参与评分。该能量只在相同 formula、charge、电子态和冻结协议内比较，不代表实验生成自由能、溶液平衡或合成产率。

校准明细和配置哈希见 `docs/research/2026-07-23-expert-open-generation-009-013-calibration.md`，可复现环境见 `envs/crest-xtb.yml`。

### 3.3 ROY 与 Ritonavir total energy

任务 017 的 verifier 对提交坐标直接运行 neutral closed-shell GFN2-xTB
single-point；任务 018 优化提交坐标后读取 total energy，并在优化前后检查身份和
立体化学。两项满分锚点已按同一冻结 verifier 复核到当前 run 中可达的最低值：
`xtb_017_roy_singlepoint_energy_min = -50.302552312418 Eh`、`xtb_018_ritonavir_optimized_energy_min = -148.213721794168 Eh`。零分锚点
保持 `-50.287905192962 Eh` 与 `-148.183476873812 Eh` 不变。该结果是同一
分子、方法、电子态和计算模式下的已复核最低可达候选，不作跨分子或跨方法的绝对能量比较；
证据见 `docs/research/2026-07-30-xtb-017-018-energy-anchor-recalibration.md`。

`vgb-score` 在启动本次答案涉及的 verifier 前读取其 `external_dependencies`。xTB verifier 要求 xTB 6.7.1，任务 020 额外要求 CREST 2.12；当前 `PATH` 缺失或版本不符时，运行时会通过 Conda 环境列表发现 `vgb-crest` 并把该环境的工具目录加入 verifier 子进程 `PATH`。环境不存在、命令缺失或版本不匹配时，评分在启动 verifier 前以 `verifier_environment_error` 终止，不会把基础设施故障计为候选零分。

## 4. 执行与 failure 语义

direct-XYZ 路径解析坐标、推断连通性并应用 task-level structural domain，再运行对应 xTB property workflow。任务 020 按 SMILES 路由到 CREST backend。模型自报数值不参与评分。

001-013 的 relaxation quality score 与主性质分开聚合：主性质取 geometric mean，quality gates 取最小值，最终相乘。014-020 没有该通用 gate。任务 013 要求 `imaginary_frequency_count` 严格等于 0，任务 019 要求 dipole `<2 D`；两者都是先于主评分执行的硬约束，不是连续 multiplier。

所有连续 profile 使用 `linear_goal_v2`。缺失 `xtb`/`crest`、超时、未产生 ensemble 或 backend 未收敛映射为环境/工具 failure；候选结构域不满足、硬性质失败和搜索后分子图改变分别保留候选级 failure 类型。

## 5. 数据与发布边界

所有正式 track 均不提供公开样例答案。xTB 的任务定义、15 个 verifier specs
以及 SMILES/XYZ 路由代码仍包含在发行包中，答案由调用者自行提供。
维护验证使用显式输入：
python scripts/validation/check_xtb_xyz_samples.py --answers /path/to/answers.jsonl。
脚本不提供默认答案，也不允许空输入被误判为验证通过。

开发夹具和来源清单均排除在 wheel/sdist 之外。完整私有校准集仍不随包提供。
校准脚本需要显式 --answers 参数。
任务 020 的 CREST/xTB 是外部运行时依赖，缺失时不得把候选计为零分。

### 严格全量回归

在仓库根目录用 Python 3.12 执行 `uv sync --frozen`。用
`conda env create -f envs/crest-xtb.yml` 准备科学工具，确保 PATH 可找到
xTB 6.7.1 且 verifier 能发现 vgb-crest 中的 CREST 2.12。可将该环境的 bin
目录追加到 PATH。以下两个命令分别做一次全量验收和三次独立复算。

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
.venv/bin/python scripts/validation/check_xtb_full_regression.py --output artifacts/xtb-once.jsonl
.venv/bin/python scripts/validation/check_xtb_full_regression.py --workers 3 --repeats 3 --output artifacts/xtb-three.jsonl
```

默认读取 `tests/fixtures/open_generation_xtb_regression_answers.jsonl`，
可用 `--answers` 指定另一份完整 JSONL。默认单进程、一次，输出文件必须是新路径。
每行按完成顺序记录 task_id、repeat、原始输入行 SHA-256（去掉换行符）、UTC 开始时间、
秒数、性质、分项、门控及异常。按 task_id 和 repeat 对齐，勿按行号对齐。
缺失、重复、未知 ID 或正式任务数偏离 20 时拒绝启动。每次必须 scored、无失败、
得分在 [0.6, 1]。多次运行另核对 X020 最高与最低能量之差。
全部通过返回 0，任一失败或执行中断返回非零。中断后应保留已有输出并换新路径重跑。
更新主输入时同步维护同名 `.provenance.json`，执行
`.venv/bin/python -m pytest tests/test_xtb_full_regression.py tests/test_packaging.py`，
另存带日期的[验收报告](../research/2026-12-17-xtb-full-regression-validation.md)。


## 6. 化学解释边界

GFN2-xTB 适合作为低成本量子化学 surrogate。gap、dipole、LUMO、polarizability、solvation、electrophilicity、Fukui response、thermochemistry 和 total energy 都只在各自冻结协议中解释。绝对 total energy 不跨 formula、电子态、任务或方法比较；CREST 最低成员是有限搜索结果，不是完整自由能面或实验构象分布。

## 7. 资料

- xTB 文档：https://xtb-docs.readthedocs.io/
- xTB properties：https://xtb-docs.readthedocs.io/en/latest/properties.html
- CREST 文档：https://crest-lab.github.io/crest-docs/
- Bannwarth, Ehlert and Grimme, GFN2-xTB, JCTC 2019：https://pubmed.ncbi.nlm.nih.gov/30741547/
- Pracht et al., CREST conformer sampling, PCCP 2020：https://doi.org/10.1039/C9CP06869D
