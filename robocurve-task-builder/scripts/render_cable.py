"""Render a closed-loop (cabledemo) demo at 640x360 through render_views: run from the task folder.
    RENDER_TASK=task.py RENDER_DIR=frames python render_cable.py render_views.py OUT MAX_STEPS"""
import sys
sys.path.insert(0, ".")
import cabledemo
cabledemo.run(sys.argv[1], sys.argv[2], int(sys.argv[3]), cam_width=640, cam_height=360, record=False)
