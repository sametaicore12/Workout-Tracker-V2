# ==========================================
#       MY PERSONAL WORKOUT TRACKER
# ==========================================

# "import" loads ready-made tools so we do not have to write them ourselves.
import csv
import io
import os
import streamlit as st

# The four keys every workout dictionary has.
FIELD_NAMES = ["exercise", "duration", "calories", "date"]

# A MET tells how hard an exercise is: 1 MET = the energy your body uses resting.
# The values come from the 2024 Adult Compendium of Physical Activities (https://pacompendium.com).
# The number in each comment is the activity code in the Compendium.
EXERCISE_METS = {
    "Walking": 3.8,   # code 17190, 2.8 to 3.4 mph
    "Running": 9.3,   # code 12050, 6 to 6.3 mph
    "Push up": 3.8,   # code 02022, moderate effort
    "Sit up": 3.8,    # code 02022
    "Pull up": 3.8,   # code 02022
    "Squats": 3.0,    # code 02056, body weight, general
    "Burpee": 7.5     # code 02020, vigorous effort
}

# The saved file sits next to this app.py file.
SAVE_FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workouts.csv")


# Extra function A: read the saved workouts from the CSV file.
def read_workouts_from_file(file_path):
    workouts = []
    # No file yet simply means no workouts yet.
    if not os.path.exists(file_path):
        return workouts
    # "with" opens the file and closes it again by itself, even after an error.
    # "utf-8-sig" is the encoding Excel understands. newline="" is needed by the csv module.
    with open(file_path, "r", encoding="utf-8-sig", newline="") as saved_file:
        reader = csv.DictReader(saved_file)
        # A completely empty file holds no workouts.
        if reader.fieldnames is None:
            return workouts
        # The header row must be exactly our four keys, otherwise the file is damaged.
        if reader.fieldnames != FIELD_NAMES:
            raise ValueError("Unexpected columns")
        # Turn each row back into a dictionary (int() also checks the numbers).
        for row in reader:
            workout = {
                "exercise": row["exercise"],
                "duration": int(row["duration"]),
                "calories": int(row["calories"]),
                "date": row["date"]
            }
            workouts.append(workout)
    return workouts


# Extra function B: save all workouts to the CSV file safely.
def save_workouts_to_file(workouts, file_path):
    # Write into a temporary file first, so a crash cannot damage the real file.
    temporary_path = file_path + ".tmp"
    # "try / except" runs the risky part. If it fails, the "except" part runs
    # as a cleanup, and "raise" passes the problem on to the caller.
    try:
        with open(temporary_path, "w", encoding="utf-8-sig", newline="") as temporary_file:
            writer = csv.DictWriter(temporary_file, fieldnames=FIELD_NAMES)
            writer.writeheader()
            writer.writerows(workouts)
        # os.replace swaps the temporary file in for the real one in one step.
        os.replace(temporary_path, file_path)
    except OSError:
        if os.path.exists(temporary_path):
            os.remove(temporary_path)
        raise


# Extra function C: estimate the calories burned.
# calories = MET x weight in kg x minutes / 60 (1 MET = 1 kcal per kg per hour).
def estimate_calories(exercise, weight_kg, duration):
    met_value = EXERCISE_METS[exercise]
    calories = met_value * weight_kg * duration / 60
    # round() gives the nearest whole number.
    return round(calories)


# Function 1: Add a new workout. Returns "" if it worked, or a message if not.
def add_workout(workouts, exercise, duration, calories, date):
    exercise = exercise.strip()
    if exercise == "":
        return "Please enter an exercise name."
    if len(exercise) > 100:
        return "The exercise name must be 100 characters or fewer."
    # Excel treats text starting with these characters as a formula.
    if exercise[0] in "=+-@":
        return "The exercise name cannot start with = + - or @."
    workout = {"exercise": exercise, "duration": duration, "calories": calories, "date": date}
    workouts.append(workout)
    return ""


# Function 2: View workout history (shown as a table).
def view_workouts(workouts):
    if len(workouts) == 0:
        st.info("No workouts recorded yet.")
    else:
        st.dataframe(workouts, hide_index=True, width="stretch", column_config={
            "exercise": st.column_config.TextColumn("Exercise"),
            "duration": st.column_config.NumberColumn("Duration (minutes)"),
            "calories": st.column_config.NumberColumn("Calories (kcal)"),
            "date": st.column_config.TextColumn("Date")
        })


# Function 3: Calculate total workout duration.
def total_duration(workouts):
    total = 0
    for workout in workouts:
        total += workout["duration"]
    return total


# Function 4: Calculate total calories burned.
def total_calories(workouts):
    total = 0
    for workout in workouts:
        total += workout["calories"]
    return total


# Function 5: Search workout. Returns the matching ones (an empty search matches all).
def search_workout(workouts, search):
    matches = []
    for workout in workouts:
        if search.lower() in workout["exercise"].lower():
            matches.append(workout)
    return matches


# ==========================================
#              THE WEB PAGE
# ==========================================

st.set_page_config(page_title="My Personal Workout Tracker", layout="wide")
st.title("MY PERSONAL WORKOUT TRACKER")

# Only a page opened as http://localhost:... may use the disk.
# Any other address (such as a live website) keeps everything in memory only.
page_address = str(st.context.url)
use_disk = page_address.startswith("http://localhost:")

# Load the workouts. st.session_state is private to each visitor.
if use_disk:
    st.caption("Your workouts are saved on this computer in workouts.csv.")
    try:
        st.session_state["workouts"] = read_workouts_from_file(SAVE_FILE_PATH)
    except Exception:
        st.error("Sorry, workouts.csv could not be read. It may be damaged or open in another program. "
                 "It has not been changed. Please fix or move it, then reload the page.")
        st.stop()
else:
    st.caption("Temporary list: it disappears when you close this page. "
               "Use Download CSV to keep it.")
    if "workouts" not in st.session_state:
        st.session_state["workouts"] = []
workouts = st.session_state["workouts"]

left_column, right_column = st.columns([1, 2], gap="large")

# Left column: the form to add a workout. It clears itself after saving.
with left_column:
    st.subheader("Add New Workout")
    # The dropdown and weight sit ABOVE the form, because widgets inside a form
    # only refresh the page when Save is pressed.
    exercise_choices = list(EXERCISE_METS)
    exercise_choices.append("Other")
    chosen_exercise = st.selectbox("Exercise", exercise_choices)
    # number_input only accepts numbers between min_value and max_value.
    weight_kg = st.number_input("Your weight (kg)", min_value=20, max_value=300, value=70)
    st.caption("Your weight is only used to work out calories. It is not saved.")
    with st.form("add_workout_form", clear_on_submit=True):
        # Only "Other" needs a name and a calories box. The listed exercises work it out.
        exercise = chosen_exercise
        calories = 0
        if chosen_exercise == "Other":
            exercise = st.text_input("Exercise name")
            calories = st.number_input("Calories burned", min_value=0, max_value=20000, value=0)
        duration = st.number_input("Duration (minutes)", min_value=1, max_value=1440, value=30)
        date = st.date_input("Workout date", format="DD/MM/YYYY")
        save_pressed = st.form_submit_button("Save", type="primary")

    if save_pressed:
        # Read the file again just before saving, so two tabs never wipe each other's workouts.
        latest_workouts = workouts
        problem = ""
        if use_disk:
            try:
                latest_workouts = read_workouts_from_file(SAVE_FILE_PATH)
            except Exception:
                problem = "Sorry, workouts.csv could not be read, so nothing was saved."
        if problem == "":
            # strftime turns the date into text like 26/12/2026.
            date_text = date.strftime("%d/%m/%Y")
            # For a listed exercise, the calories are worked out from the weight and duration.
            if chosen_exercise != "Other":
                calories = estimate_calories(chosen_exercise, weight_kg, duration)
            problem = add_workout(latest_workouts, exercise, duration, calories, date_text)
        if problem == "" and use_disk:
            try:
                save_workouts_to_file(latest_workouts, SAVE_FILE_PATH)
            except OSError:
                problem = ("Sorry, the workout could not be saved. Is workouts.csv open in "
                           "another program? Close it and try again.")
        # Only show "saved" if every step worked.
        if problem == "":
            st.session_state["workouts"] = latest_workouts
            workouts = latest_workouts
            if chosen_exercise == "Other":
                st.success("Workout successfully saved!")
            else:
                st.success("Workout successfully saved! Estimated " + str(calories) + " kcal.")
        else:
            st.error(problem)

# Right column: totals, search, history and download.
with right_column:
    card_one, card_two = st.columns(2)
    card_one.metric("Total Workout Duration", str(total_duration(workouts)) + " minutes",
                    border=True)
    card_two.metric("Estimated Calories Burned", str(total_calories(workouts)) + " kcal",
                    border=True)
    search_text = st.text_input("Search workout", placeholder="Type part of an exercise name")
    matches = search_workout(workouts, search_text)
    if len(workouts) > 0 and len(matches) == 0:
        st.warning("No matching workout found.")
    else:
        if search_text != "" and len(matches) > 0:
            st.success("Workout Found!")
        view_workouts(matches)
    # Build the CSV text for the download button (utf-8-sig so Excel opens it correctly).
    download_buffer = io.StringIO(newline="")
    download_writer = csv.DictWriter(download_buffer, fieldnames=FIELD_NAMES)
    download_writer.writeheader()
    download_writer.writerows(workouts)
    st.download_button("Download CSV", data=download_buffer.getvalue().encode("utf-8-sig"),
                       file_name="workouts.csv", mime="text/csv", type="primary")
