import os
import time

import mph
from pathlib import Path
from time import perf_counter as now
import numpy as np
import uuid
from scipy.interpolate import griddata
import logger_config

mph.config.log.addFilter(logger_config.MPhLoggerFilter())


class Interpolator:
    def __init__(self, data):
        self.points = data[:, :3]
        self.values = data[:, 3]

    def __call__(self, point, method='linear'):
        result = griddata(self.points, self.values, point, method=method)
        return result


class PrimitiveTimer:
    def __init__(self, margin=4, padding=18):
        self.t0 = None
        self.margin = margin
        self.padding = padding

    def start(self, step):
        print(' ' * self.margin + f'{step:{self.padding}}', end='', flush=True)
        self.t0 = now()

    @staticmethod
    def cancel(reason=''):
        print(reason, flush=True)

    def stop(self):
        elapsed = now() - self.t0
        print(f'{elapsed:.1f} seconds', flush=True)


# Define a Timer class to measure elapsed time
class Timer:
    def __init__(self, task_name="Task"):
        self.task_name = task_name  # Initialize the task name for custom labeling

    # This method is called when entering the 'with' block
    def __enter__(self):
        self.start_time = time.time()  # Record the start time
        return self  # Return the Timer instance for potential use within the 'with' block

    # This method is called when exiting the 'with' block
    def __exit__(self, exc_type, exc_value, traceback):
        self.end_time = time.time()  # Record the end time
        self.elapsed_time = self.end_time - self.start_time  # Calculate the elapsed time
        # Print a custom message with the task name and elapsed time
        print(f"{self.task_name} took time: {self.elapsed_time:.1f}s")


class BlockCarver:
    _count = 0
    _is_done = False

    def __init__(self, model):
        self.model = model

    def add_block(self, corner, size, geo_name="geom1"):
        # the room is 5 * 4 * 2.6
        self._count += 1
        self.model.geom(geo_name).feature().create(f"block{self._count}", f"Block")
        self.model.geom(geo_name).feature(f"block{self._count}").set("pos", list(map(str, corner)))
        self.model.geom(geo_name).feature(f"block{self._count}").set("size", list(map(str, size)))

    def clear(self):
        if self._is_done:
            self.model.geom("geom1").feature().remove("diff")
            self._is_done = False
        for i in range(1, self._count + 1):
            self.model.geom("geom1").feature().remove(f"block{i}")
        self._count = 0

    def finalize(self, base_name="imp1", geo_name="geom1"):
        if self._is_done:
            raise UserWarning("The carver has finalized before! ")
        self._is_done = True
        self.model.geom(geo_name).feature().create("diff", "Difference")
        self.model.geom(geo_name).feature("diff").selection("input").set(base_name)
        block_list = [f"block{i}" for i in range(1, self._count + 1)]
        self.model.geom(geo_name).feature("diff").selection("input2").set(block_list)
        self.model.geom(geo_name).run("fin")


class DiffuserFormer:
    block_size = (0.3, 0.3)  # bottom size of a block
    numbers = (12, 5)  # number of blocks
    length = (0, 1.0)  # range of length
    origin = (0, 0.2, 0.95)  # origin coords
    coords_mapping = (2, 0, 1)  # how real xyz correspond local dimensions

    def __init__(self, carver: BlockCarver):
        self.carver = carver
        self.lengths = None

    def set_lengths(self, lengths: np.ndarray):
        if lengths.shape != self.numbers:
            raise ValueError("Lengths must have same shape as numbers")
        elif not np.all((lengths >= self.length[0]) & (lengths <= self.length[1])):
            raise ValueError("Incorrect lengths")
        self.lengths = lengths

    def randomize_lengths(self):
        self.set_lengths(np.random.uniform(self.length[0], self.length[1], self.numbers))

    def update(self, geo_name="geom1"):
        if self.carver is None:
            raise UserWarning("Carver has not been initialized!")
        if self.lengths is None:
            raise ValueError("Lengths has not been initialized!")
        self.carver.clear()
        for x_n in range(self.numbers[0]):
            for y_n in range(self.numbers[1]):
                if self.lengths[x_n][y_n] == 0:
                    continue
                local_coords = (self.block_size[0] * x_n, self.block_size[1] * y_n, 0)
                public_coords = (
                    self.origin[0] + local_coords[self.coords_mapping[0]],
                    self.origin[1] + local_coords[self.coords_mapping[1]],
                    self.origin[2] + local_coords[self.coords_mapping[2]],
                )
                local_size = (self.block_size[0], self.block_size[1], self.lengths[x_n][y_n])
                public_size = (
                    local_size[self.coords_mapping[0]],
                    local_size[self.coords_mapping[1]],
                    local_size[self.coords_mapping[2]],
                )
                self.carver.add_block(public_coords, public_size, geo_name)
        self.carver.finalize()


class RoomEnvironment:
    def __init__(self, cores, filename):
        self.client = mph.start(cores=cores, version="6.1")
        file = list(Path.cwd().glob(filename))[0]
        self.raw_model = self.client.load(file)
        self.model = self.raw_model.java
        self.carver = BlockCarver(self.model)
        self.diffuser = DiffuserFormer(self.carver)
        self.interp = None
        self.has_data = False

    def set_freq(self, freq):
        self.model.param().set("f0", str(freq) + "[Hz]")

    def mesh(self, mesh_name="mesh1"):
        self.model.mesh(mesh_name).run()

    def solve(self, study_name="Study 1"):
        self.raw_model.solve(study_name)

    def save(self, filename=""):
        if not filename:
            filename = "_" + "temp" + ".mph"
        self.model.save(filename)

    def set_interp(self, filename=""):
        if not filename:
            filename = "_" + str(uuid.uuid4()) + ".csv"
        if not self.has_data:
            self.model.result().export().create("data1", "Data")
            self.has_data = True
        self.model.result().export("data1").set("filename", filename)
        self.model.result().export("data1").set("expr", "p")
        self.model.result().export("data1").run()
        points = np.genfromtxt(filename, delimiter=',', comments="%")
        if filename[0] == "_":
            os.remove(filename)
        self.interp = Interpolator(points)


def main():
    timer = PrimitiveTimer()
    timer.start('Loading')
    try:
        cores = 16
        room = RoomEnvironment(cores, "acoustics_of_a_room.mph")
        room.set_freq(250)
        timer.stop()
    except Exception as e:
        timer.cancel('Failed.\n' + "\n".join(e.args))
        raise e

    timer.start('Processing')
    try:
        room.diffuser.randomize_lengths()
        room.diffuser.update()
        room.diffuser.randomize_lengths()
        room.diffuser.lengths[2][3] = 0
        room.diffuser.update()
        room.mesh()
        room.solve()
        timer.stop()
    except NotImplementedError as e:
        timer.cancel('Failed.\n' + "\n".join(e.args))
        raise e

    timer.start('Post-processing')
    try:
        room.set_interp(filename="_pressure.csv")
        room.save()
        timer.stop()
    except Exception as e:
        timer.cancel('Failed.\n' + "\n".join(e.args))
        raise e


if __name__ == '__main__':
    main()
