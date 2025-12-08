import asyncio
import subprocess
import os
import random
import argparse

scene_names = [
    "scope",
    "rules",
    "shape",
    "comet",
    "march",
    "text",
]


async def main():
  parser = argparse.ArgumentParser()
  parser.add_argument(
      "-a",
      "--audio",
      type=bool,
      action=argparse.BooleanOptionalAction,
      default=False,
      help='enable audio input and add audio-reactive "scope" scene (default: %(default)s)',
  )
  parser.add_argument(
      "-s",
      "--scene",
      choices=list(range(len(scene_names))) + scene_names,
      help="play only one of the scenes, accepts an index or a scene name",
  )
  args = parser.parse_args()
  scene_idx = None

  if args.scene and args.scene.isdecimal():
    scene_idx = int(args.scene.idx)
    if scene_idx < 0 and scene_idx >= len(scene_names):
      scene_idx = None

  if args.scene and scene_idx == None:
    for i in range(len(scene_names)):
      if scene_names[i] == args.scene:
        scene_idx = i
        break

  audio = False
  if args.audio:
    audio = True

  stop_x11()
  start_x11()

  proc = start_glsl_viewer(audio)
  await asyncio.sleep(1)

  scope_scene = 0
  text_scene = 5
  skip_text_scene = False
  other_scenes = [1, 2, 3, 4]
  prev_scene = 6
  text_scene_probability = 0.3

  if scene_idx != None:
    skip_text_scene = True
    other_scenes = [scene_idx]

  if audio:
    other_scenes.append(scope_scene)

  while True:
    if proc.stdin == None:
      return

    if random.random() < text_scene_probability and not skip_text_scene:
      prev_scene = show_scene(proc, text_scene, prev_scene)
      await asyncio.sleep(12)

    prev_scene = show_scene(proc, random.choice(other_scenes), prev_scene)

    await asyncio.sleep(32)

    proc.terminate()
    proc.wait()
    stop_x11()
    proc = run_standalone("shanat")
    await asyncio.sleep(32)
    proc.terminate()
    proc.wait()
    start_x11()
    proc = start_glsl_viewer(audio)
    await asyncio.sleep(1)


def stop_x11():
  pp = subprocess.Popen(["scripts/stop-x11.sh"])
  pp.wait()


def start_x11():
  pp = subprocess.Popen(["scripts/start-x11.sh"])
  pp.wait()


def run_standalone(name):
  pp = subprocess.Popen("standalone/" + name)
  return pp


def start_glsl_viewer(audio):
  cmd = [
      "glslViewer", "src/main.frag",
      # "--fullscreen",
      "--undecorated",
      "-w", "720",
      "-h", "576",
      "-fps", "12",
      "-u_perryMonochrome", "assets/perry-monochrome.png",
      "-u_paperTexture", "assets/paper.jpg",
      "-u_textTexture", "assets/pedal-expo-text.png",
  ]

  if audio:
    cmd.append("-a")

  print(cmd)

  proc = subprocess.Popen(
      cmd,
      stdin=subprocess.PIPE,
      encoding="utf8",
      env={
          "DISPLAY": ":0",
          "XAUTHORITY": "/home/gabor/.Xauthority",
          "PATH": os.environ["PATH"],
      },
  )

  return proc

def show_scene(proc, scene, prev_scene):
  if scene == prev_scene:
    prev_scene = 100

  proc.stdin.write(
      "defines,SCENE_{}\nundefine,SCENE_{}\n".format(scene + 1, prev_scene + 1)
  )
  proc.stdin.flush()
  return scene


asyncio.run(main())
