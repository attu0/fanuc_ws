# FANUC LR Mate Description

![RViz visualization](images/rviz.png)

This package provides the FANUC LR Mate description and RViz launch files.

## Launch the model

From the workspace root, run:

```bash
source install/setup.bash
ros2 launch fanuc_lrmate_description view_lrmate.launch.py robot_model:=lrmate200id
```