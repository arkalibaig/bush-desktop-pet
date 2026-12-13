# Bush Desktop Pet

My grey cat Bush as a pixel pet on my Linux Mint desktop. He visits, does cat things, then leaves so he isn't a distraction.

![Bush](demo.gif)

## A visit
- Climbs out of a hole head first, stretches and wanders around
- Chases a mouse (about once every 20 minutes)
- Sits, grooms, naps, rolls, plays with a ball and sometimes meows
- After 5 to 10 minutes says bye and goes home, then comes back a few minutes later

## Run it
```bash
python3 -m venv bush-env
source bush-env/bin/activate
python -m pip install PyQt6
python bush.py
```
`python bush.py --test` gives short visits. Drag him to pick him up, right click to close.
