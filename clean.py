"""
Compacts Comsol models in the working directory.

Loads each Comsol model (`.mph` file) in the current folder, removes
solution and mesh data, resets the modeling history, then saves the
model file under its original name, effectively compacting its size.
"""

########################################
# Dependencies                         #
########################################
import mph
from pathlib import Path
from time import perf_counter as now
from diffuser import PrimitiveTimer


########################################
# Main                                 #
########################################

# Display welcome message.
print('Compacting Comsol models in the current folder.')

# Start Comsol client.
print('Running Comsol client on single processor core.')
client = mph.start(cores="6.1")

# Loop over model files.
timer = PrimitiveTimer()
for file in Path.cwd().glob('*.mph'):

    name = file.relative_to(Path.cwd())
    print(f'{name}:')

    timer.start('Loading')
    try:
        model = client.load(file)
        timer.stop()
    except Exception as e:
        timer.cancel('Failed.')
        raise e

    timer.start('Clearing')
    model.clear()
    timer.stop()

    timer.start('Resetting')
    try:
        model.reset()
        timer.stop()
    except Exception:
        timer.cancel('Failed.')

    timer.start('Saving')
    model.save()
    timer.stop()