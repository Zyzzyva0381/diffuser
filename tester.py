from multiprocessing import Process
from multiprocessing import Queue
from multiprocessing import cpu_count
from queue import Empty
import numpy as np
import diffuser


class Tester:
    frequencies = list(map(int, np.geomspace(20, 500, 5)))
    points_path = "random_points.csv"

    def __init__(self):
        self.points = np.genfromtxt(self.points_path, delimiter=',', comments="%")

    def worker(self, jobs, results, lengths):
        try:
            freq = jobs.get(block=False)
        except Empty:
            return
        room = diffuser.RoomEnvironment(None, "acoustics_of_a_room.mph")
        while True:
            room.set_freq(freq)
            room.diffuser.set_lengths(lengths)
            room.diffuser.update()
            room.mesh()
            room.solve()
            room.set_interp()
            magnitudes = []
            for point in self.points:
                magnitudes.append(room.interp(point).item())
            results.put([freq, magnitudes])
            try:
                freq = jobs.get(block=False)
            except Empty:
                break

    def boss(self, lengths, consecutive=False):
        jobs = Queue()
        for frequency in self.frequencies:
            jobs.put(frequency)
        results = Queue()

        processes = []
        workers = cpu_count()
        if not consecutive:
            for _ in range(workers):
                process = Process(target=self.worker, args=(jobs, results, lengths))
                processes.append(process)
                process.start()
            for worker in processes:
                worker.join()
        else:
            for _ in range(workers):
                process = Process(target=self.worker, args=(jobs, results, lengths))
                processes.append(process)
                process.start()
                process.join()

        results_list = []
        while not results.empty():
            results_list.append(results.get())
        return dict(results_list)

    @staticmethod
    def concat_features(results):
        features = []
        for freq in sorted(results.keys()):
            features.append(results[freq])
        return np.array(features)

    @staticmethod
    def get_reward(features):
        return np.var(np.log(np.sqrt((features ** 2).sum(0) * 0.063) / 2e-5))


def main():
    timer = diffuser.Timer()
    timer.start("Start")
    np.random.seed(1919810)
    numbers1 = np.random.uniform(*diffuser.DiffuserFormer.length, size=diffuser.DiffuserFormer.numbers)
    numbers2 = np.full(diffuser.DiffuserFormer.numbers, diffuser.DiffuserFormer.length[1])
    test = Tester()
    results1 = test.boss(numbers1)
    print("results1:", results1)
    features1 = test.concat_features(results1)
    print("features1:", features1)
    reward1 = test.get_reward(features1)
    print("reward1:", reward1)
    results2 = test.boss(numbers2)
    print("results2:", results2)
    features2 = test.concat_features(results2)
    print("features2:", features2)
    reward2 = test.get_reward(features2)
    print("reward2:", reward2)


if __name__ == '__main__':
    main()
