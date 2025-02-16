from stable_baselines3.common.evaluation import evaluate_policy
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3 import DDPG, A2C, SAC
import gymnasium as gym
from gymnasium import spaces
import numpy as np
import tester
import diffuser


class RoomEnv(gym.Env):
    def __init__(self, switch_p, switch_seed, max_step):
        super(RoomEnv, self).__init__()
        self.action_space = spaces.Box(*diffuser.DiffuserFormer.length, diffuser.DiffuserFormer.numbers,
                                       dtype=np.float32)
        self.observation_space = spaces.Box(- float("inf"), float("inf"),
                                            (len(tester.Tester.frequencies), len(tester.Tester.points)))
        self.switch_p = switch_p
        self.switch_generator = np.random.Generator(np.random.PCG64(switch_seed))
        self.switch_state = bool(self.switch_generator.integers(0, 2))
        self.steps = -1
        self.max_step = max_step

    def reset(self, seed=None, options=None):
        super().reset(seed=seed, options=options)
        action = self.action_space.sample()
        features, _, _, _, _ = self.step(action)
        return features, {}  # empty info dict

    def step(self, action):
        self.steps += 1
        if not self.action_space.contains(action):
            raise ValueError("%r is not a valid action" % action)
        test = tester.Tester()
        if self.switch_generator.uniform(0, 1) < self.switch_p:
            self.switch_state = not self.switch_state
        mph_file = "room_left.mph" if self.switch_state else "room_right.mph"
        results = test.boss(action, mph_file)
        features = test.concat_features(results)
        reward = 1 / test.get_reward(features)
        terminated = False
        truncated = self.steps >= self.max_step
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
    env = make_vec_env(RoomEnv, n_envs=1, env_kwargs=dict(switch_p=0.1, switch_seed=0, max_step=40))

    model = A2C("MlpPolicy", env, verbose=1)

    mean_reward, std_reward = evaluate_policy(model, env, n_eval_episodes=10, warn=False)

    # print(f"mean_reward: {mean_reward:.2f} +/- {std_reward:.2f}")
    #
    # model.learn(5000)
    #
    # mean_reward, std_reward = evaluate_policy(model, env, n_eval_episodes=10)
    #
    # print(f"mean_reward:{mean_reward:.2f} +/- {std_reward:.2f}")


if __name__ == "__main__":
    main()
