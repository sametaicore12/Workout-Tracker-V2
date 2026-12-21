# My Personal Workout Tracker (version 2)

A small Streamlit web app for logging workouts. It started as a console program and keeps the same ideas: a list of dictionaries, and the functions `add_workout`, `view_workouts`, `total_duration`, `total_calories` and `search_workout`. Version 2 adds an exercise dropdown that works out the calories for you.

## What it does

- Choose an exercise from a dropdown: Walking, Running, Push up, Sit up, Pull up, Squats, Burpee or Other.
- Enter your weight (kg) and the duration (minutes). The app works out the calories burned for you.
- Choose "Other" to type your own exercise name and calories.
- See the total workout duration and the estimated calories burned.
- Search the history by part of an exercise name (upper or lower case both work).
- View the full history in a table and download it as a CSV file.

## How the calories are worked out

Each exercise has a MET value (how hard the exercise is, where 1 MET is the energy your body uses at rest).

```
calories = MET x weight in kg x minutes / 60
```

The result is rounded to a whole number. The MET values come from the Compendium below.

These numbers are estimates only. They are not medical advice. Real calories burned depend on the person and how hard they work.

Your weight is only used to work out calories. It is not saved anywhere: it is not in `workouts.csv` and not in the downloaded CSV.

## Credit

MET values: Herrmann SD, Willis EA, Ainsworth BE, et al. 2024 Adult Compendium of Physical Activities. Journal of Sport and Health Science, 2024;13(1):6-12. https://pacompendium.com

## Install and run

You need Python 3.12.

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Then open http://localhost:8501 in your browser. Press Ctrl+C in the terminal to stop.

## Where data is saved

- Run on your own computer (a `http://localhost:` address): workouts are saved in `workouts.csv` next to `app.py`.
- Any other address (for example a live website): nothing is written to disk. Each visitor has a private temporary list that disappears when the page is closed. Use the Download CSV button to keep it.

## Project files

- `app.py` - the whole app
- `requirements.txt` - the one dependency (Streamlit)
- `.streamlit/config.toml` - the colour theme
- `.gitignore` - files that should not be uploaded
- `README.md` - this file
