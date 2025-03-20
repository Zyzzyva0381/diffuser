from multiprocessing import Process
from multiprocessing import Queue
from multiprocessing import cpu_count
from queue import Empty
import numpy as np
import diffuser
import logging
import logger_config

logger_config.pray_for_no_bugs()
logger = logging.getLogger("tester")


class Tester:
    frequencies = [176]  # list(map(round, np.linspace(20, 150, 5)))
    points_path = "random_points.csv"
    points = np.genfromtxt(points_path, delimiter=',', comments="%")

    def __init__(self):
        pass

    def worker(self, jobs, results, lengths, mph_file):
        try:
            freq = jobs.get(block=False)
        except Empty:
            return
        room = diffuser.RoomEnvironment(None, mph_file)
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

    def boss(self, lengths, mph_file, consecutive=False):  # no randomness involved
        logger.debug(f"Trying lengths: \n{lengths}")
        jobs = Queue()
        for frequency in self.frequencies:
            jobs.put(frequency)
        results = Queue()

        processes = []
        workers = cpu_count()
        if not consecutive:
            for _ in range(workers):
                process = Process(target=self.worker, args=(jobs, results, lengths, mph_file))
                processes.append(process)
                process.start()
            for worker in processes:
                worker.join()
        else:
            for _ in range(workers):
                process = Process(target=self.worker, args=(jobs, results, lengths, mph_file))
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
        features = np.array(features)
        if len(features) < len(Tester.frequencies):
            raise RuntimeError("Some (or all) frequencies are missing")
        return 20 * np.log(np.sqrt(((features * 0.00001) ** 2)) / 2e-5) / np.log(10)

    @staticmethod
    def get_reward(features):
        var = np.var(features / np.mean(features, axis=1, keepdims=True))
        logger.info(f"Variation is {var}")
        return var


class FakeTester(Tester):
    def worker(self, jobs, results, lengths, mph_file):
        try:
            freq = jobs.get(block=False)
        except Empty:
            return
        while True:
            magnitudes = []
            for point in self.points:
                magnitudes.append(1 + np.mean(point).item() + np.mean(lengths).item() + freq / 100)
            results.put([freq, magnitudes])
            try:
                freq = jobs.get(block=False)
            except Empty:
                break


def main():
    timer = diffuser.PrimitiveTimer()
    timer.start("Start")
    np.random.seed(114514)
    numbers1 = np.random.uniform(*diffuser.DiffuserFormer.length, size=diffuser.DiffuserFormer.numbers)
    numbers2 = numbers1
    test = Tester()
    results1 = test.boss(numbers1, mph_file="room_left.mph")
    print("results1:", results1)
    features1 = test.concat_features(results1)
    print("features1:", features1)
    reward1 = test.get_reward(features1)
    print("reward1:", reward1)
    results2 = test.boss(numbers2, mph_file="room_right.mph")
    print("results2:", results2)
    features2 = test.concat_features(results2)
    print("features2:", features2)
    reward2 = test.get_reward(features2)
    print("reward2:", reward2)


if __name__ == '__main__':
    main()
