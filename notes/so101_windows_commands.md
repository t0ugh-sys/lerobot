# SO101 Windows Commands

This note summarizes the common `lerobot` commands used on Windows for a SO101 leader/follower setup.

## Ports

- Leader arm: `COM8`
- Follower arm: `COM9`

Check ports in PowerShell if needed:

```powershell
Get-CimInstance Win32_SerialPort | Select-Object DeviceID, Name
```

## Setup Motor IDs

Leader:

```bash
lerobot-setup-motors --teleop.type=so101_leader --teleop.port=COM8
```

Follower:

```bash
lerobot-setup-motors --robot.type=so101_follower --robot.port=COM9
```

Notes:

- During `setup-motors`, connect only the motor named in the prompt.
- This step assigns bus IDs. It is not calibration.

## Calibrate

Leader:

```bash
lerobot-calibrate --teleop.type=so101_leader --teleop.port=COM8 --teleop.id=my_awesome_leader_arm
```

Follower:

```bash
lerobot-calibrate --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm
```

Notes:

- On Windows, use `COMx` ports, not `/dev/ttyACM0`.
- If calibration fails with `Magnitude ... exceeds 2047`, the arm is not at a true mechanical middle position, or a joint is assembled off-center.
- Follower calibration may show only 5 joints because `wrist_roll` is intentionally excluded from that range capture step.

## Teleoperate

```bash
lerobot-teleoperate --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm --teleop.type=so101_leader --teleop.port=COM8 --teleop.id=my_awesome_leader_arm
```

## Record Dataset

Example:

```bash
lerobot-record --robot.type=so101_follower --robot.port=COM9 --robot.id=my_awesome_follower_arm --robot.cameras="{ side: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: 'MJPG'}}" --teleop.type=so101_leader --teleop.port=COM8 --teleop.id=my_awesome_leader_arm --display_data=true --dataset.repo_id=seeedstudio123/test --dataset.num_episodes=5 --dataset.single_task="Grab the black cube" --dataset.push_to_hub=false --dataset.episode_time_s=30 --dataset.reset_time_s=30
```

Parameter meanings:

- `lerobot-record`
  Start dataset recording.
- `--robot.type=so101_follower`
  Use the SO101 follower arm as the robot being controlled.
- `--robot.port=COM9`
  Serial port for the follower control board.
- `--robot.id=my_awesome_follower_arm`
  Calibration/config identifier for the follower arm.
- `--robot.cameras=...`
  Attach camera configuration to the follower observations.
- `side`
  Camera name/key in the recorded observation.
- `type: opencv`
  Use the OpenCV camera backend.
- `index_or_path: 0`
  Use detected camera `0`.
- `width: 640`
  Capture width.
- `height: 480`
  Capture height.
- `fps: 30`
  Capture frame rate.
- `fourcc: 'MJPG'`
  Request MJPG for the webcam stream.
- `--teleop.type=so101_leader`
  Use the SO101 leader arm as the teleoperation device.
- `--teleop.port=COM8`
  Serial port for the leader control board.
- `--teleop.id=my_awesome_leader_arm`
  Calibration/config identifier for the leader arm.
- `--display_data=true`
  Show the live data display while recording.
- `--dataset.repo_id=seeedstudio123/test`
  Dataset name/path used for local storage, and for Hub upload if enabled.
- `--dataset.num_episodes=5`
  Record 5 episodes.
- `--dataset.single_task="Grab the black cube"`
  Task description stored with the dataset.
- `--dataset.push_to_hub=false`
  Keep the dataset local only.
- `--dataset.episode_time_s=30`
  Record 30 seconds per episode.
- `--dataset.reset_time_s=30`
  Leave 30 seconds between episodes for reset.

Notes:

- If the dataset directory already exists, either change `--dataset.repo_id` or add `--resume=true`.
- If `COM9` cannot connect, verify the follower is still on `COM9` before retrying.

## Common Issues

- `PermissionError: could not open port 'COMx'`
  Another program is holding the serial port. Close serial monitors, Arduino IDE, VS Code serial tools, and retry.

- `There is no status packet!`
  A motor is not responding on the bus. Check power, cabling, ID assignment, and serial chain continuity.

- `Magnitude ... exceeds 2047`
  Reposition the arm closer to its true middle pose before calibration. If it keeps happening, one joint is likely mounted off by a tooth.

## Cameras

Find OpenCV cameras:

```bash
lerobot-find-cameras opencv
```

Find RealSense cameras:

```bash
lerobot-find-cameras realsense
```

Notes:

- Do not copy inline explanation text such as `# or realsense...` into the command on Windows terminals.
- Current detection result on this machine:
  - `Camera 0`: OpenCV, `640x480`, `30 FPS`
  - `Camera 1`: OpenCV, `640x480`, `30 FPS`
- Captured test images are saved under `outputs\captured_images`.
