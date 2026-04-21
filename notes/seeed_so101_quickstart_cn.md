# Seeed SO100/SO101 + LeRobot 完整实操笔记

基于 Seeed Studio 官方文档整理，并补充了当前项目在 Windows 下的实际差异、训练恢复方法、常见错误和建议流程。

官方文档：

- https://wiki.seeedstudio.com/cn/lerobot_so100m/
- Hugging Face 官方仓库：https://github.com/huggingface/lerobot
- Hugging Face 官方文档：https://huggingface.co/docs/lerobot/index

官方文档相关段落：

- 电源与规格说明：Seeed Wiki 第 `规格参数` 段
- 安装 LeRobot：Seeed Wiki 第 `安装 LeRobot` 段
- `setup-motors`：Seeed Wiki 第 `校准舵机并组装机械臂` 段
- `calibrate`：Seeed Wiki 第 `校准机械臂` 段
- `teleoperate` / 摄像头 / `record` / `replay` / `train`：Seeed Wiki 后续章节

## 1. 这份文档解决什么问题

Seeed 官方文档流程是对的，但有几个地方对新手不够友好：

- 默认按 Linux `/dev/ttyACM*` 写，Windows 用户容易直接抄错
- `leader` 和 `follower` 参数空间不同，容易混用
- 注释和 shell 续行写法混在示例里，Windows 下容易误复制
- 本地训练、恢复训练和 checkpoint 在 Windows 下有额外坑
- 只给命令，没有明确解释“这一步到底在做什么”

这份笔记的目标是：

- 让你按正确顺序走完一遍
- 明确每一步的作用
- 记录你当前仓库里已经验证过的命令

## 1.1 官方 LeRobot 是什么

Hugging Face 官方 `LeRobot` 不是单一模型，而是一整套机器人学习框架。官方 README 明确覆盖：

- 机器人硬件接入接口
- `LeRobotDataset` 数据集格式
- 多种策略训练与推理
- 真实机器人与部分仿真/远程控制工作流

所以更准确地说：

`LeRobot = 机器人硬件接口 + 数据采集 + 策略训练 + 推理部署工具链`

## 1.2 官方现在支持什么

根据官方仓库 README，主要包括：

### 官方支持的策略

- 模仿学习：
  - `ACT`
  - `Diffusion`
  - `VQ-BeT`
  - `Multitask DiT Policy`
- 强化学习：
  - `HIL-SERL`
  - `TDMPC`
  - `QC-FQL`（README 标记为 coming soon）
- VLA：
  - `Pi0Fast`
  - `Pi0.5`
  - `GR00T N1.5`
  - `SmolVLA`
  - `XVLA`

### 官方支持的硬件

- `SO100`
- `LeKiwi`
- `Koch`
- `HopeJR`
- `OMX`
- `EarthRover`
- `Reachy2`
- `OpenARM`
- `Unitree G1`
- 以及 `gamepad`、`keyboard`、`phone` 等 teleop 设备

## 1.3 Seeed SO101 和官方 LeRobot 的关系

你当前这条线不是两套系统，而是：

- `Hugging Face LeRobot`：底层框架
- `Seeed SO100/SO101`：基于 LeRobot 做的硬件落地和教程整合

也就是说：

- Seeed 提供的是 `SO100/SO101` 的装配、电源、端口、校准、实操教程
- LeRobot 提供的是统一的软件接口、数据集、策略训练和部署能力

你现在做的：

`SO101 leader/follower -> teleoperate -> record -> train`

本质上就是在跑 `LeRobot` 的标准工作流，只是目标硬件换成了 Seeed 的 SO101。

## 2. 官方支持范围

根据 Seeed 官方文档：

- 支持 `SO-ARM100`
- 支持 `SO-ARM101`
- 支持 `Leader Arm` + `Follower Arm`
- 支持 LeRobot 数据采集、训练和部署
- 官方重点平台：
  - Ubuntu 22.04 x86
  - Jetson Orin

当前你已经在 Windows + Conda 环境下验证了：

- `setup-motors`
- `calibrate`
- `teleoperate`
- `record`
- `replay`
- `train`

因此这份笔记会优先写 Windows 实操版，同时保留官方 Linux 对应含义。

## 3. 硬件、电源和环境前提

### 3.1 电源

官方 Wiki 明确写了这个危险点：

- `SO101 标准版`：所有电源都是 `5V`
- `SO101 Pro`：
  - `Leader` 校准和使用阶段用 `5V`
  - `Follower` 校准和使用阶段用 `12V`

这条一定要优先确认。供电不对时，常见现象是：

- 串口能识别但舵机不响应
- `There is no status packet!`
- 校准时写寄存器失败
- 录制或控制时掉线

### 3.2 官方环境

Seeed Wiki 给出的环境建议：

- Ubuntu x86:
  - Ubuntu 22.04
  - CUDA 12+
  - Python 3.10
  - Torch 2.6
- Jetson Orin:
  - JetPack 6.0 / 6.1
  - 暂不支持 6.2
  - Python 3.10
  - Torch 2.3+

### 3.3 当前项目实际环境

你当前项目已经实际跑通过的组合大致是：

- Windows
- Conda Python 3.10
- `lerobot 0.4.4`
- 训练阶段使用兼容的 GPU 版：
  - `torch==2.7.1+cu128`
  - `torchvision==0.22.1+cu128`
  - `torchaudio==2.7.1+cu128`

## 4. 总流程图

建议严格按这个顺序做：

1. 查清 `leader` 和 `follower` 分别对应哪个串口
2. 给 `leader` / `follower` 分别执行 `setup-motors`
3. 给 `leader` / `follower` 分别执行 `calibrate`
4. 连接 `leader + follower`，先跑 `teleoperate`
5. 接入摄像头并确认 `find-cameras`
6. 录制数据 `record`
7. 可选做 `replay`
8. 训练 `train`
9. 需要时从 checkpoint `resume`

不要跳步，尤其不要在没校准完时直接录数据。

## 4.1 官方 LeRobot vs Seeed SO101 实操流程对比

两者核心流程其实一致，但关注重点不同。

### 官方 LeRobot 流程

官方更强调“框架能力”和“统一接口”，典型思路是：

1. 安装 LeRobot
2. 接入机器人硬件
3. 配置 teleop 或策略
4. 接入相机
5. 录制 `LeRobotDataset`
6. 训练策略
7. 在真实机器人或仿真中评估/部署

官方视角的重点是：

- 机器人抽象接口
- 数据集格式
- 策略训练与评估
- 多硬件统一工作流

### Seeed SO101 流程

Seeed 更强调“把 SO101 真正跑起来”，典型顺序是：

1. 确认供电类型
2. 查串口
3. `setup-motors`
4. 机械臂装配
5. `calibrate`
6. `teleoperate`
7. 配摄像头
8. `record`
9. `replay`
10. `train`

Seeed 视角的重点是：

- 电源和硬件接线
- 电机 ID
- 校准姿态
- Windows/Linux 串口差异
- 面向 SO100/SO101 的具体落地

### 一句话对比

- 官方 LeRobot：更像“平台和框架文档”
- Seeed SO101：更像“具体硬件操作手册”

### 对你当前最有价值的组合方式

最实用的做法是两者结合：

1. 用 `Seeed` 文档完成硬件初始化和接线校准
2. 用 `LeRobot` 官方思路理解数据集、策略和训练部署
3. 具体命令以当前项目本地验证过的版本为准

## 5. 串口识别

### 5.1 官方思路

官方命令：

```bash
lerobot-find-port
```

原理是：

1. 先扫描当前所有串口
2. 提示你拔掉控制板
3. 再做一次扫描
4. 看少了哪个端口

### 5.2 Windows 实际建议

在 Windows 下，这个方法并不总是稳定，因为：

- 端口可能不会变化
- 同一个板子重插后还是原来的 `COMx`
- 系统刷新有延迟

更稳的方式：

```powershell
Get-CimInstance Win32_SerialPort | Select-Object DeviceID, Name
```

分别只插一块板来确认：

- `leader -> COM8`
- `follower -> COM9`

你当前项目里实际常用的是：

- `leader: COM8`
- `follower: COM9`

但这不是永远固定，换 USB 口后可能变化。

## 6. setup-motors：给电机写 ID

### 6.1 这一步在做什么

这一步不是校准。

它的作用是：

- 给每个舵机分配唯一总线 ID
- 建立“关节名 <-> 电机 ID”映射

比如：

- `shoulder_pan -> 1`
- `shoulder_lift -> 2`
- `elbow_flex -> 3`
- `wrist_flex -> 4`
- `wrist_roll -> 5`
- `gripper -> 6`

### 6.2 官方 Linux 命令

Follower:

```bash
lerobot-setup-motors \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM0
```

Leader:

```bash
lerobot-setup-motors \
  --teleop.type=so101_leader \
  --teleop.port=/dev/ttyACM0
```

### 6.3 Windows 命令

Follower:

```powershell
lerobot-setup-motors --robot.type=so101_follower --robot.port=COM9
```

Leader:

```powershell
lerobot-setup-motors --teleop.type=so101_leader --teleop.port=COM8
```

### 6.4 关键注意事项

- 每次只接提示中的那一个电机
- 当前这一步只写 ID，不是整臂控制
- `leader` 用 `--teleop.*`
- `follower` 用 `--robot.*`

### 6.5 你已经验证过的现象

例如：

```text
Connect the controller board to the 'gripper' motor only and press enter.
'gripper' motor id set to 6
```

这表示 ID 写成功了。

## 7. calibrate：校准机械中心和量程

### 7.1 这一步在做什么

校准的核心是：

- 建立原始编码值和机械姿态之间的映射
- 确定关节中心参考
- 记录关节活动范围

### 7.2 官方 Linux 命令

Follower:

```bash
lerobot-calibrate \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM0 \
  --robot.id=my_awesome_follower_arm
```

Leader:

```bash
lerobot-calibrate \
  --teleop.type=so101_leader \
  --teleop.port=/dev/ttyACM1 \
  --teleop.id=my_awesome_leader_arm
```

### 7.3 Windows 命令

Follower:

```powershell
lerobot-calibrate --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm
```

Leader:

```powershell
lerobot-calibrate --teleop.type=so101_leader --teleop.port=COM8 --teleop.id=my_awesome_leader_arm
```

### 7.4 中位姿态怎么理解

校准时的“中位”不是程序自动算出来的，而是：

1. 你先把每个关节摆到“机械中间”
2. 程序读取当前原始编码值
3. 用这个位置作为校准参考

最简单原则：

- 不到左极限
- 不到右极限
- 连杆姿态自然
- 离两边限位大致对称

### 7.5 你已经验证过的实际行为

Follower 校准时，程序会提示：

```text
Move all joints except 'wrist_roll' sequentially through their entire ranges of motion.
```

所以表里只显示 5 个关节是正常的，`wrist_roll` 在这一步被排除了。

### 7.6 常见错误

#### 错误 1：`There is no status packet!`

这通常不是中位姿态错，而是某个电机没回包。

重点检查：

- 电机供电
- 串联线缆
- 电机 ID
- 某一级总线链路是否断开

#### 错误 2：`Magnitude ... exceeds 2047`

这通常发生在 `leader` 校准时，表示：

- 当前摆的“机械中位”不够居中
- 或某个关节装配偏齿

如果多次微调后还是超 `2047`，优先怀疑：

- `shoulder_lift`
- `elbow_flex`
- `wrist_flex`

## 8. teleoperate：主从联调

### 8.1 这一步在做什么

用 `leader` 去实时控制 `follower`。

在进入采集或训练前，这一步必须先跑通。

### 8.2 官方 RGB 单摄示例

```bash
lerobot-teleoperate \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM0 \
  --robot.id=my_awesome_follower_arm \
  --robot.cameras="{ front: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: "MJPG"}}" \
  --teleop.type=so101_leader \
  --teleop.port=/dev/ttyACM1 \
  --teleop.id=my_awesome_leader_arm \
  --display_data=true
```

### 8.3 Windows 单摄版

```powershell
lerobot-teleoperate --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm --robot.cameras="{ front: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: 'MJPG'}}" --teleop.type=so101_leader --teleop.port=COM8 --teleop.id=my_awesome_leader_arm --display_data=true
```

### 8.4 双摄版

```powershell
lerobot-teleoperate --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm --robot.cameras="{ front: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: 'MJPG'}, side: {type: opencv, index_or_path: 1, width: 640, height: 480, fps: 30, fourcc: 'MJPG'}}" --teleop.type=so101_leader --teleop.port=COM8 --teleop.id=my_awesome_leader_arm --display_data=true
```

## 9. 摄像头接入

### 9.1 官方支持

官方示例里既有：

- `opencv` 普通 RGB 相机
- `orbbec` 深度相机

### 9.2 查找相机

OpenCV 相机：

```powershell
lerobot-find-cameras opencv
```

RealSense：

```powershell
lerobot-find-cameras realsense
```

### 9.3 Windows 实际坑

不要把示例里的注释一起复制进去，比如：

```text
# or realsense for Intel Realsense cameras
```

否则会报：

```text
unrecognized arguments
```

### 9.4 当前机器已识别结果

你已经识别到：

- `Camera 0`
- `Camera 1`

并且都是：

- `640x480`
- `30 FPS`

### 9.5 先用几个摄像头

对你当前 `SO101 + 抓黑色方块` 任务，建议：

- 先用 `1 个` 摄像头
- 放在工作区前上方斜视
- 画面里同时看到：
  - 夹爪
  - 目标
  - 放置区

双摄可以后续再加，不必一开始上。

## 10. record：录制数据集

### 10.1 官方单/双摄思路

官方文档录制时主要是：

- 连接 `leader` 和 `follower`
- 配置相机
- 指定任务描述
- 指定 episode 数量和每段时长

### 10.2 当前项目单摄可用命令

```powershell
lerobot-record --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm --robot.cameras="{ side: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: 'MJPG'}}" --teleop.type=so101_leader --teleop.port=COM8 --teleop.id=my_awesome_leader_arm --display_data=true --dataset.repo_id=seeedstudio123/test --dataset.num_episodes=5 --dataset.single_task="Grab the black cube" --dataset.push_to_hub=false --dataset.episode_time_s=30 --dataset.reset_time_s=30
```

### 10.3 参数含义

- `--robot.*`
  follower 配置
- `--teleop.*`
  leader 配置
- `--robot.cameras`
  相机配置
- `--dataset.repo_id`
  数据集名字
- `--dataset.num_episodes`
  录制多少段
- `--dataset.single_task`
  任务描述
- `--dataset.episode_time_s`
  每段持续多久
- `--dataset.reset_time_s`
  每段间隔多久

### 10.4 你已经遇到过的本地目录问题

如果出现：

```text
FileExistsError: ... \.cache\huggingface\lerobot\seeedstudio123\test
```

说明这个 `repo_id` 对应的数据集目录已经存在。

解决方法：

- 换一个新的 `repo_id`
- 或加 `--resume=true`
- 或删除旧目录

### 10.5 录多少段

对你的单任务“抓黑色方块”场景：

- `5 段`：只够验证流程
- `30~50 段`：可以开始试
- `100~200 段`：更靠谱

### 10.6 录什么样的数据

推荐：

- 每段都是完整成功过程
- 方块初始位置有变化
- 机械臂初始姿态有变化
- 轨迹允许有自然变化
- 目标始终在相机可见区域

不推荐：

- 每次完全同一个位置
- 大量抖动
- 长时间乱修正
- 目标经常看不见

### 10.7 抓到后放到哪里

先设一个固定放置区。

例如：

- 桌面右前方一个小框
- 或右上角一个固定区域

先不要让放置区也随机变化，否则任务难度会明显升高。

## 11. replay：回放某一段数据

```powershell
lerobot-replay --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm --dataset.repo_id=seeedstudio123/test --dataset.episode=0
```

作用：

- 将录好的第 0 段动作重新发给 follower

风险：

- 会驱动真机运动
- 运行前确认工作区安全

## 12. train：训练策略

### 12.1 官方 ACT 示例

```bash
lerobot-train \
  --dataset.repo_id=${HF_USER}/so101_test \
  --policy.type=act \
  --output_dir=outputs/train/act_so101_test \
  --job_name=act_so101_test \
  --policy.device=cuda \
  --wandb.enable=false \
  --steps=300000
```

本地数据集版本，官方建议额外加：

```bash
--policy.push_to_hub=false
```

### 12.2 当前项目实际可用命令

这版 `lerobot` 实际还要求显式给出 `policy.repo_id`。

推荐先小步数试跑：

```powershell
lerobot-train --dataset.repo_id=seeedstudio123/test --policy.type=act --policy.repo_id=seeedstudio123/act_so101_test --output_dir=outputs/train/act_so101_test --job_name=act_so101_test --policy.device=cuda --wandb.enable=false --policy.push_to_hub=false --steps=1000
```

### 12.3 你已经验证过的训练结论

你当前已经实际跑通了：

- `1K`
- `5K`
- `10K`
- `20K`

并成功保存 checkpoint。

### 12.4 为什么之前会报错

#### 错误 1：缺少 `policy.repo_id`

这版本地仓库会要求：

```text
ValueError: 'policy.repo_id' argument missing
```

所以即使：

```text
--policy.push_to_hub=false
```

也仍建议始终加上：

```text
--policy.repo_id=namespace/model_name
```

#### 错误 2：输出目录已存在

如果你重用同一个 `output_dir`，会报：

```text
FileExistsError: Output directory ... already exists
```

解决：

- 换新目录
- 或配合 `resume=true`

## 13. resume：恢复训练

### 13.1 官方写法

官方示例：

```bash
lerobot-train \
  --config_path=outputs/train/act_so101_test/checkpoints/last/pretrained_model/train_config.json \
  --resume=true
```

### 13.2 当前项目的 Windows 实际情况

你在 Windows 下有两个实际坑：

1. `config_path` 必须指向真实存在的本地文件
2. 原版 `last` symlink 在 Windows 上会因为权限报错

所以恢复训练最稳的是直接指向具体步数目录：

```powershell
lerobot-train --resume=true --config_path=outputs\train\act_so101_test\checkpoints\005000\pretrained_model\train_config.json --steps=10000
```

或：

```powershell
lerobot-train --resume=true --config_path=outputs\train\act_so101_test\checkpoints\010000\pretrained_model\train_config.json --steps=20000
```

### 13.3 你已经验证过的结果

你已经成功从：

- `001000`
- `005000`

恢复并继续训练到：

- `10000`
- `20000`

## 14. Windows checkpoint 权限补丁

### 14.1 原始问题

你在 Windows 下遇到过：

```text
OSError: [WinError 1314] 客户端没有所需的特权
```

失败点在：

- `checkpoints\last` 创建 symlink

### 14.2 当前仓库已做的修复

文件：

[train_utils.py](D:\workspace\lerobot\src\lerobot\utils\train_utils.py)

当前逻辑：

- 先尝试创建 `checkpoints\last` symlink
- 如果 Windows 权限不够
- 自动回退为复制一个 `last` 目录

这样就不会再因为 checkpoint 保存而中断训练。

## 15. 支持的策略

根据 Seeed 文档和仓库：

### 模仿学习

- `ACT`
- `Diffusion Policy`
- `VQ-BeT`

### 强化学习

- `HIL-SERL`
- `TDMPC`

### VLA

- `SmolVLA`
- `Pi0`
- `Pi0.5`
- `GR00T N1.5`

### 你当前最推荐

对你现在的单任务 SO101 抓取：

- 第一选择：`ACT`
- 第二选择：`Diffusion Policy`

不建议第一步就直接上 `SmolVLA / Pi0 / GR00T`，因为：

- 训练更重
- 显卡要求更高
- 你当前数据量还不够大

## 16. SmolVLA 的显卡建议

Seeed Wiki 给了 `SmolVLA` 的训练示例，但没有明确写死显卡型号。

结合本地仓库配置：

- 默认 VLM 骨干是 `SmolVLM2-500M-Video-Instruct`
- 图像会处理到 `512x512`
- 示例直接用 `batch_size=64`

更实际的建议是：

- 推理/试跑：`12GB` 显存起步
- 小 batch 微调：`24GB` 更现实
- 大 batch 按示例训：`48GB+` 更靠谱

对你当前 SO101 小数据任务，继续用 `ACT` 更务实。

## 17. 当前已验证的重要命令

### 查相机

```powershell
lerobot-find-cameras opencv
```

### leader setup

```powershell
lerobot-setup-motors --teleop.type=so101_leader --teleop.port=COM8
```

### follower setup

```powershell
lerobot-setup-motors --robot.type=so101_follower --robot.port=COM9
```

### leader calibrate

```powershell
lerobot-calibrate --teleop.type=so101_leader --teleop.port=COM8 --teleop.id=my_awesome_leader_arm
```

### follower calibrate

```powershell
lerobot-calibrate --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm
```

### teleoperate

```powershell
lerobot-teleoperate --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm --teleop.type=so101_leader --teleop.port=COM8 --teleop.id=my_awesome_leader_arm
```

### record

```powershell
lerobot-record --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm --robot.cameras="{ side: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: 'MJPG'}}" --teleop.type=so101_leader --teleop.port=COM8 --teleop.id=my_awesome_leader_arm --display_data=true --dataset.repo_id=seeedstudio123/test --dataset.num_episodes=5 --dataset.single_task="Grab the black cube" --dataset.push_to_hub=false --dataset.episode_time_s=30 --dataset.reset_time_s=30
```

### replay

```powershell
lerobot-replay --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm --dataset.repo_id=seeedstudio123/test --dataset.episode=0
```

### ACT 训练

```powershell
lerobot-train --dataset.repo_id=seeedstudio123/test --policy.type=act --policy.repo_id=seeedstudio123/act_so101_test --output_dir=outputs/train/act_so101_test --job_name=act_so101_test --policy.device=cuda --wandb.enable=false --policy.push_to_hub=false --steps=1000
```

### 恢复到更大步数

```powershell
lerobot-train --resume=true --config_path=outputs\train\act_so101_test\checkpoints\005000\pretrained_model\train_config.json --steps=10000
```

## 18. 结论：你应该怎么做

如果你现在重新开始，最推荐流程是：

1. 先确认 `leader/follower` 串口
2. 做完两边 `setup-motors`
3. 做完两边 `calibrate`
4. 用 `teleoperate` 验证主从跟随
5. 固定一个单摄像头
6. 先录 `30~50` 段完整成功抓取
7. 先用 `ACT` 训练
8. 如果流程稳定，再逐步增加数据和策略复杂度

## 参考链接

- Seeed 官方文档：https://wiki.seeedstudio.com/cn/lerobot_so100m/
- LeRobot 仓库：https://github.com/huggingface/lerobot
- Seeed LeRobot 分支参考：官方 Wiki 中使用的是 `https://github.com/Seeed-Projects/lerobot.git`
