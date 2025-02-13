from multiprocessing import Process
from multiprocessing import Queue
from multiprocessing import cpu_count
from queue import Empty
import numpy as np
import diffuser


class Tester:
    frequencies = [20, 29, 41, 58, 84, 120, 171, 245, 350, 500]
    points_path = "random_points.csv"

    def __init__(self):
        self.points = np.genfromtxt(self.points_path, delimiter=',', comments="%")

    def worker(self, jobs, results, lengths):
        try:
            freq = jobs.get(block=False)
        except Empty:
            return
        room = diffuser.RoomEnvironment(cpu_count(), "acoustics_of_a_room.mph")
        while True:
            room.set_freq(freq)
            room.diffuser.set_lengths(lengths)
            room.diffuser.update()
            room.mesh()
            room.solve()
            room.set_interp()
            magnitudes = []
            for point in self.points:
                magnitudes.append(room.interp(point))
            results.put([freq, magnitudes])
            try:
                freq = jobs.get(block=False)
            except Empty:
                break

    def boss(self, lengths):
        jobs = Queue()
        for frequency in self.frequencies:
            jobs.put(frequency)
        results = Queue()

        processes = []
        workers = cpu_count()
        for _ in range(workers):
            process = Process(target=self.worker, args=(jobs, results, lengths))
            processes.append(process)
            process.start()

        for worker in processes:
            worker.join()

        results_list = []
        while not results.empty():
            results_list.append(results.get())
        return dict(results_list)


def main():
    timer = diffuser.Timer()
    timer.start("Start")
    numbers = np.random.uniform(*diffuser.DiffuserFormer.length, size=diffuser.DiffuserFormer.numbers)
    test = Tester()
    print(test.boss(numbers))
    timer.stop()


if __name__ == '__main__':
    main()
