from typing import Optional, Union

import gymnasium as gym
import numpy as np
from gymnasium import spaces
from stable_baselines3 import DDPG
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.evaluation import evaluate_policy
from stable_baselines3.common.type_aliases import PolicyPredictor

import diffuser
import logging
import logger_config
import tester

logger_config.pray_for_no_bugs()
logger = logging.getLogger("rl_test")


class Idiot(PolicyPredictor):
    def __init__(self, max_stride, seed):
        self.max_stride = max_stride
        self.random_generator = np.random.Generator(np.random.PCG64(seed))

    def predict(
            self,
            observation: Union[np.ndarray, dict[str, np.ndarray]],
            state: Optional[tuple[np.ndarray, ...]] = None,
            episode_start: Optional[np.ndarray] = None,
            deterministic: bool = False,
    ) -> tuple[np.ndarray, Optional[tuple[np.ndarray, ...]]]:
        # action_space = spaces.Box(-self.max_stride, self.max_stride, diffuser.DiffuserFormer.numbers,
        #                           dtype=np.float32)
        sample = self.random_generator.uniform(-self.max_stride, self.max_stride,
                                               diffuser.DiffuserFormer.numbers).astype(np.float32)
        logger.debug("Decided action: " + np.array_repr(sample))
        return np.array([sample]), None


class RoomEnv(gym.Env):
    def __init__(self, switch_steps, switch_seed, max_step_count, max_stride, init_length_seed):
        super(RoomEnv, self).__init__()
        self.configuration_space = spaces.Box(*diffuser.DiffuserFormer.length, diffuser.DiffuserFormer.numbers,
                                              dtype=np.float32)
        room_space = spaces.Box(- float("inf"), float("inf"),
                                (len(tester.Tester.frequencies), len(tester.Tester.points)))
        self.observation_space = spaces.Dict({"configuration": self.configuration_space, "room": room_space})
        self.action_space = spaces.Box(-max_stride, max_stride, diffuser.DiffuserFormer.numbers,
                                       dtype=np.float32)

        self.switch_generator = np.random.Generator(np.random.PCG64(switch_seed))
        self.switch_state = None
        self.switch_steps = switch_steps  # The range of the interval between switches

        self.init_length_generator = np.random.Generator(np.random.PCG64(init_length_seed))

        self.step_count = -1
        self.max_step_count = max_step_count
        self.last_room = None
        self.switch_indices = []

        self.configuration = None

    def reset(self, seed=None, options=None):  # init state may differ between episodes!
        logger.info("Perform reset")
        self.step_count = -1
        super().reset(seed=seed, options=options)

        self.configuration = self.init_length_generator.uniform(*diffuser.DiffuserFormer.length,
                                                                diffuser.DiffuserFormer.numbers).astype(np.float32)

        self.switch_state = bool(self.switch_generator.integers(0, 2))
        self.switch_indices = []
        index = 0
        while index < self.max_step_count:
            index += self.switch_generator.integers(*self.switch_steps).item()
            if index <= self.max_step_count:
                self.switch_indices.append(index)
        logger.info(f"The state of source during reset of env is: {self.switch_state}, "
                    f"while Switch indices are: {self.switch_indices}")

        action = np.zeros(self.action_space.sample().shape, dtype=np.float32)
        features, _, _, _, _ = self.step(action)
        return features, {}  # empty info dict

    def step(self, action):
        self.step_count += 1
        logger.info(f"Now is step {self.step_count}")
        if not self.action_space.contains(action):
            raise ValueError("%r is not a valid action" % action)
        self.configuration = ((self.configuration - diffuser.DiffuserFormer.length[0] + action)
                              % (diffuser.DiffuserFormer.length[1] - diffuser.DiffuserFormer.length[0])
                              + diffuser.DiffuserFormer.length[0])
        # self.configuration = np.clip(self.configuration + action, *diffuser.DiffuserFormer.length)
        if self.step_count in self.switch_indices:
            self.switch_state = not self.switch_state
            logger.info(f"Switched source to: {self.switch_state}")
        test = tester.Tester()
        mph_file = "room_left.mph" if self.switch_state else "room_right.mph"
        try:
            results = test.boss(self.configuration, mph_file)
            this_room = test.concat_features(results)
            self.last_room = this_room
        except RuntimeError:
            this_room = self.last_room
            logger.warning(f"Room feature concat failed in step {self.step_count}, using last step's as a substitute")
        except Exception as exception:
            this_room = self.last_room
            logger.warning(f"Room feature calculation failed, using last step's as a substitute: {exception}")
        features = {"configuration": self.configuration, "room": this_room}
        reward = None
        if self.step_count:  # if step 0, it means reset, no reward required
            reward = 1 / test.get_reward(features["room"])
        terminated = False
        truncated = self.step_count >= self.max_step_count
        info = {}

        return (
            features,
            reward,
            terminated,
            truncated,
            info,
        )

    def close(self):
        pass


def main():
    max_stride = 0.05

    logger_config.start()

    env = make_vec_env(RoomEnv, n_envs=1, env_kwargs=dict(switch_steps=(8, 12), switch_seed=0, max_step_count=50,
                                                          max_stride=max_stride, init_length_seed=1))

    model = Idiot(max_stride, 1)

    logger.info("Evaluating Idiot")
    mean_reward, std_reward = evaluate_policy(model, env, n_eval_episodes=4, warn=False)

    logger.info(f"mean_reward: {mean_reward:.2f} +/- {std_reward:.2f}\n")

    env = make_vec_env(RoomEnv, n_envs=1, env_kwargs=dict(switch_steps=(8, 12), switch_seed=0, max_step_count=50,
                                                          max_stride=max_stride, init_length_seed=1))

    model = DDPG("MultiInputPolicy", env, verbose=1, seed=1)

    logger.info("Evaluating DDPG")
    mean_reward, std_reward = evaluate_policy(model, env, n_eval_episodes=4, warn=False)

    logger.info(f"mean_reward: {mean_reward:.2f} +/- {std_reward:.2f}\n")

    logger.info("Learning ...")
    model.learn(300)
    model.save("_learned_model")
    logger.info("Learning complete. \n")

    logger.info("Evaluating DDPG after learning")
    mean_reward, std_reward = evaluate_policy(model, env, n_eval_episodes=4)

    logger.info(f"mean_reward:{mean_reward:.2f} +/- {std_reward}\n")

    env = make_vec_env(RoomEnv, n_envs=1, env_kwargs=dict(switch_steps=(8, 12), switch_seed=1, max_step_count=50,
                                                          max_stride=max_stride, init_length_seed=1))

    logger.info("Evaluating DDPG after learning and seed-changing")
    mean_reward, std_reward = evaluate_policy(model, env, n_eval_episodes=4)

    logger.info(f"mean_reward:{mean_reward:.2f} +/- {std_reward}\n")
    logger.info(f"Done. ")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.critical(e)
        raise e
