import pygame
from abstract_car import AbstractCar
from utils import scale_image
from itertools import permutations
import numpy as np

# Based on https://github.com/techwithtim/Pygame-Car-Racer

GRASS = scale_image(pygame.image.load("imgs/grass.jpg"), 2.5)
TRACK = scale_image(pygame.image.load("imgs/track.png"), 0.9)

TRACK_BORDER = scale_image(pygame.image.load("imgs/track-border.png"), 0.9)
TRACK_BORDER_MASK = pygame.mask.from_surface(TRACK_BORDER)

FINISH = pygame.image.load("imgs/finish.png")
FINISH_MASK = pygame.mask.from_surface(FINISH)
FINISH_POSITION = (130, 250)

RED_CAR = scale_image(pygame.image.load("imgs/red-car.png"), 0.35)
GREEN_CAR = scale_image(pygame.image.load("imgs/green-car.png"), 0.35)
PURPLE_CAR = scale_image(pygame.image.load("imgs/purple-car.png"), 0.35)
GRAY_CAR = scale_image(pygame.image.load("imgs/grey-car.png"), 0.35)

WIDTH, HEIGHT = TRACK.get_width(), TRACK.get_height()
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racing Game!")

pygame.font.init()  # Initialize the font module
FONT = pygame.font.Font(None, 24)  # Use a default font with size 24

FPS = 60

track_path = [(180, 175), (175, 119), (110, 70), (56, 133), (70, 481), (328, 731), (404, 700), (418, 530), (507, 480),
              (600, 551), (613, 715), (731, 713),
              (734, 399), (611, 357), (409, 343), (433, 257), (702, 258), (738, 123), (601, 71), (303, 78), (275, 387),
              (176, 388), (178, 320)]



def generate_checkpoints(track_path, num_checkpoints=200):
    checkpoints = []
    for i in range(len(track_path) - 1):
        x1, y1 = track_path[i]
        x2, y2 = track_path[i + 1]
        for t in np.linspace(0, 1, num_checkpoints // len(track_path)):
            x = x1 + t * (x2 - x1)
            y = y1 + t * (y2 - y1)
            checkpoints.append((int(x), int(y)))
    return checkpoints


CHECKPOINTS = generate_checkpoints(track_path)


def draw_checkpoints(win, checkpoints, visible=False):
    if visible:
            for x, y in checkpoints:
                pygame.draw.circle(win, (0, 255, 0), (x, y), 5)


class Game:
    def __init__(self, width, height, fps=60):
        self.win = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Racing Game")
        self.clock = pygame.time.Clock()
        self.fps = fps
        self.cars = []  # List to hold car objects
        self.images = [(TRACK, (0, 0)),
                       (FINISH, FINISH_POSITION), (TRACK_BORDER, (0, 0))]
        self.running = True

    def add_car(self, car):
        """Add a car to the game."""
        if not isinstance(car, AbstractCar):
            raise ValueError("Only instances of AbstractCar or its subclasses can be added.")

        if len(self.cars) == 0:
            car.set_image(RED_CAR)
            # car.set_position((150, 200))
            car.set_position((180, 200))
            # car.set_position((180, 160))
            # car.set_position((404, 680))
            # car.set_position((150, 160))
            # car.set_position((736, 713))
        elif len(self.cars) == 1:
            car.set_image(GREEN_CAR)
            car.set_position((150, 200))
        if len(self.cars) == 2:
            car.set_image(GRAY_CAR)
            car.set_position((180, 160))
        elif len(self.cars) == 3:
            car.set_image(PURPLE_CAR)
            car.set_position((150, 160))

        car.reset()
        self.cars.append(car)

    def draw(self):
        """Draw the background and all cars."""
        for img, pos in self.images:
            self.win.blit(img, pos)

        for car in self.cars:
            car.draw(self.win)

        pygame.display.update()

    def check_collisions(self):

        for car in self.cars:
            if car.collide(TRACK_BORDER_MASK):
                car.bounce()

        """Check for collisions between cars."""
        for i, car1 in enumerate(self.cars):
            for j, car2 in enumerate(self.cars):
                if i != j and car1.collide_car(car2):
                    car1.bounce()
                    car2.bounce()
                    # print(f"Collision between Car {i+1} and Car {j+1}!")

    def check_finish_line(self):

        finished = []

        for car in self.cars:
            finish_poi_collide = car.collide(FINISH_MASK, *FINISH_POSITION)
            if finish_poi_collide != None:
                if finish_poi_collide[1] == 0:
                    car.bounce()
                else:
                    finished.append(car.get_name())
                    self.cars.remove(car)

        return finished

    def move_cars(self):
        for car in self.cars:
            car.update_progress(CHECKPOINTS)

        for car in self.cars:
            _, distances = car.get_rays_and_distances(TRACK_BORDER_MASK)
            car_distances = car.get_distances_to_cars(self.cars)
            state = [distances, car_distances, car.get_progress()]

            if isinstance(car, ImageBasedAgent):
                current_state_img = car.get_current_state()

            action = car.choose_action(state)
            car.perform_action(action)

            _, next_distances = car.get_rays_and_distances(TRACK_BORDER_MASK)
            next_car_distances = car.get_distances_to_cars(self.cars)
            next_state = [next_distances, next_car_distances, car.get_progress()]

            if isinstance(car, ImageBasedAgent):
                next_state_img = car.get_current_state()
                car.update_weights(state, action, next_state, self.cars, current_state_img, next_state_img)


    def run(self):
        """Main game loop."""
        who_finished_first = []
        while self.running and len(self.cars) != 0:
            self.clock.tick(self.fps)
            draw_checkpoints(self.win, CHECKPOINTS, visible=False)
            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

            self.move_cars()
            self.check_collisions()
            finish_lines = self.check_finish_line()
            if len(finish_lines) != 0:
                who_finished_first.append(finish_lines)

            self.draw()

        pygame.quit()
        print("Game over!")
        print(who_finished_first)
        return who_finished_first


class PlayerCar(AbstractCar):

    def __init__(self, name):
        super().__init__(name)

    def choose_action(self, state):
        """
        Perform an action based on the input.

        Actions:
        - "forward": Move the car forward.
        - "backward": Move the car backward.
        - "left": Turn the car left.
        - "right": Turn the car right.
        - "stop": Reduce the car's speed.
        """

        keys = pygame.key.get_pressed()

        if keys[pygame.K_UP]:
            return "forward"
        elif keys[pygame.K_DOWN]:
            return "backward"
        elif keys[pygame.K_LEFT]:
            return "left"
        elif keys[pygame.K_RIGHT]:
            return "right"
        else:
            return "stop"


class PlayerCar2(AbstractCar):

    def __init__(self, name):
        # Call the AbstractCar init method
        super().__init__(name)

    def choose_action(self, state):
        """
        Determines the next action for the car based on the current state of the environment.

        Parameters:
            state (list): A 3-element list representing the car's current state:
                - state[0]: A list of 8 float values representing distances to the track border
                            in 8 directions (every 45 degrees, starting from forward).
                - state[1]: A list of 8 float values representing distances to the nearest car
                           in the same 8 directions.
                - state[2]: A 2-element list representing progress information:
                            - state[2][0]: The index of the closest checkpoint.
                            - state[2][1]: The car's progress, e.g., distance to the next checkpoint
                                           or normalized progress value.

        Returns:
            - "forward": Move the car forward.
            - "backward": Move the car backward.
            - "left": Turn the car left.
            - "right": Turn the car right.
            - "stop": Reduce the car's speed.
            """

        """INSERT YOUR CODE HERE"""

        keys = pygame.key.get_pressed()

        if keys[pygame.K_w]:
            return "forward"
        elif keys[pygame.K_s]:
            return "backward"
        elif keys[pygame.K_a]:
            return "left"
        elif keys[pygame.K_d]:
            return "right"
        else:
            return "stop"


import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import random
from collections import deque
import cv2


class DQN(nn.Module):
    def __init__(self, input_shape, num_actions):
        super(DQN, self).__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(input_shape[0], 32, kernel_size=8, stride=4),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.Conv2d(32, 64, kernel_size=4, stride=2),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.Conv2d(64, 64, kernel_size=3, stride=1),
            nn.BatchNorm2d(64),
            nn.ReLU()
        )

        conv_out_size = self._get_conv_out(input_shape)
        self.fc = nn.Sequential(
            nn.Linear(conv_out_size, 512),
            nn.ReLU(),
            nn.Linear(512, num_actions))

    def _get_conv_out(self, shape):
        o = self.conv(torch.zeros(1, *shape))
        return int(np.prod(o.size()))

    def forward(self, x):
        conv_out = self.conv(x).view(x.size()[0], -1)
        return self.fc(conv_out)



class ImageBasedAgent(AbstractCar):
    def __init__(self, name,
                 learning_rate=0.001,
                 discount_factor=0.95,
                 exploration_rate= 1.0,
                 exploration_decay=0.997,
                 min_epsilon=0.1,
                 replay_memory_size=10000,
                 batch_size=64):

        super().__init__(name)
        self.game = None
        self.visited_checkpoints = set()
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.exploration_rate = exploration_rate
        self.exploration_decay = exploration_decay
        self.min_epsilon = min_epsilon
        self.batch_size = batch_size

        self.image_width = 100
        self.image_height = 100
        self.frame_stack = 4
        self.state_buffer = deque(maxlen=self.frame_stack)

        self.num_actions = 5
        self.model = DQN((self.frame_stack, self.image_height, self.image_width), self.num_actions)
        self.target_model = DQN((self.frame_stack, self.image_height, self.image_width), self.num_actions)
        self.target_model.load_state_dict(self.model.state_dict())
        self.target_update_freq = 1000

        self.optimizer = optim.Adam(self.model.parameters(), lr=self.learning_rate)
        self.criterion = nn.SmoothL1Loss()

        self.replay_memory = deque(maxlen=replay_memory_size)
        self.total_steps = 0

        self.total_reward = 0
        self.possible_positions = [(180, 200)]
        self.last_list_state = None
        self.global_step_counter = 0
        self.episode_count = 0
        self.last_checkpoint = -1

    def get_current_state(self):
        crop_size = 200
        half_crop = crop_size // 2

        temp_surface = pygame.Surface((WIDTH, HEIGHT))

        for img, pos in self.game.images:
            if img != GRASS:
                temp_surface.blit(img, pos)

        draw_checkpoints(temp_surface, CHECKPOINTS, visible=True)

        for car in self.game.cars:
            car.draw(temp_surface)

        full_image = pygame.surfarray.array3d(temp_surface)
        full_image = np.transpose(full_image, (1, 0, 2))

        center_x = int(self.x)
        center_y = int(self.y)

        top = max(center_y - half_crop, 0)
        bottom = min(center_y + half_crop, HEIGHT)
        left = max(center_x - half_crop, 0)
        right = min(center_x + half_crop, WIDTH)

        cropped_image = full_image[top:bottom, left:right, :]

        if cropped_image.shape[0] != crop_size or cropped_image.shape[1] != crop_size:
            padded = np.zeros((crop_size, crop_size, 3), dtype=np.uint8)
            padded[:cropped_image.shape[0], :cropped_image.shape[1], :] = cropped_image
            cropped_image = padded

        green_image = np.zeros_like(cropped_image)
        green_image[:, :, 1] = cropped_image[:, :, 1]
        image = cv2.resize(green_image, (self.image_width, self.image_height))
        image = image / 255.0

        if len(self.state_buffer) == 0:
            for _ in range(self.frame_stack):
                self.state_buffer.append(image)
        else:
            self.state_buffer.append(image)

        state = np.stack([frame[:, :, 1] for frame in self.state_buffer], axis=0)
        return torch.FloatTensor(state).unsqueeze(0)

    def choose_action(self, state):
        self.last_list_state = state
        state_img = self.get_current_state()

        if np.random.rand() < self.exploration_rate:
            action = np.random.choice(["forward", "backward", "left", "right", "stop"])
        else:
            with torch.no_grad():
                q_values = self.model(state_img).numpy()[0]
            action_idx = np.argmax(q_values)
            action = ["forward", "backward", "left", "right", "stop"][action_idx]

        self.last_action = action
        self.total_steps += 1
        self.global_step_counter = +1
        return action

    def calculate_reward(self, state, next_state, cars):
        reward = 0
        next_progress = next_state[2][0]

        if next_progress != self.last_checkpoint:
            self.last_checkpoint = next_progress
            if next_progress not in self.visited_checkpoints:
                self.visited_checkpoints.add(next_progress)
                reward += next_progress  # nagroda za nowy checkpoint

        if self.collide(TRACK_BORDER_MASK):
            reward -= 50  # Kara za uderzenie w ścianę

        for car in cars:
            if car is not self and self.collide_car(car):
                reward -= 5  # Kara za kolizję z innym autem

        # Kara za bliskość ściany
        if state[0][6] < 80:
            reward -= 10

        if state[0][5] < 20 or state[0][7] < 20:
            reward -= 7.5

        if state[0][7] > state[0][5]:
            if self.last_action == "right":
                reward += 4
        if state[0][5] > state[0][7]:
            if self.last_action == "left":
                reward += 4

        if state[0][6] > 50:
            if self.last_action == "forward":
                reward += 5  # Nagroda za jazdę do przodu
        if state[0][6] < 30:
            if self.last_action == "backward":
                reward += 1  # Nagroda za jazdę do tyłu

        if state[0][6] > 50:
            if self.last_action == "backward":
                reward -= 7  # Kara za jazdę do tyłu

        # Kara za akcję "stop"
        if self.last_action == "stop" and state[0][6] > 80:
            reward -= 4

        return reward

    def store_experience(self, state, action, reward, next_state, done):
        action_idx = ["forward", "backward", "left", "right", "stop"].index(action)
        self.replay_memory.append((state, action_idx, reward, next_state, done))

    def update_model(self):
        if len(self.replay_memory) < self.batch_size:
            return

        batch = random.sample(self.replay_memory, self.batch_size)
        states, actions, rewards, next_states, dones = zip(*batch)
        states = torch.cat(states)
        next_states = torch.cat(next_states)
        actions = torch.LongTensor(actions)
        rewards = torch.FloatTensor(rewards)
        dones = torch.FloatTensor(dones)
        current_q = self.model(states).gather(1, actions.unsqueeze(1))

        with torch.no_grad():
            next_actions = self.model(next_states).argmax(1)
            next_q_values = self.target_model(next_states)
            next_q = next_q_values.gather(1, next_actions.unsqueeze(1)).squeeze()
            target_q = rewards + (1 - dones) * self.discount_factor * next_q

        loss = self.criterion(current_q.squeeze(), target_q)
        self.optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)

        self.optimizer.step()

        if self.global_step_counter % self.target_update_freq == 0:
            self.target_model.load_state_dict(self.model.state_dict())

    def update_weights(self, state, action, next_state, cars, current_state_img, next_state_img):
        reward = self.calculate_reward(state, next_state, cars)
        self.total_reward += reward
        done = (self.total_reward < -5000) or (
                    isinstance(state, list) and state[2][0] == 100) or self.total_steps > 3000

        self.store_experience(current_state_img, action, reward, next_state_img, done)
        self.update_model()

        if done:
            self.reset_environment()

    def reset_environment(self):
        self.total_steps = 0
        self.exploration_rate = max(0.1, self.exploration_rate * self.exploration_decay)

        self.episode_count += 1
        print(f"Episode {self.episode_count} finished - "
              f"Total Reward: {self.total_reward}, "
              f"Epsilon: {self.exploration_rate:.4f}, "
              f"Buffer size: {len(self.replay_memory)}/{self.replay_memory.maxlen}")

        model_filename = f"model_ep_{self.episode_count}_nowe_9_{self.name}.pt"
        self.save_model(model_filename)
        print(f"Model saved to {model_filename}")

        self.total_reward = 0
        self.state_buffer.clear()
        random_position = random.choice(self.possible_positions)
        self.set_position(random_position)
        self.reset()

    def save_model(self, filename):
        torch.save(self.model.state_dict(), filename)

    def load_model(self, filename):
        self.model.load_state_dict(torch.load(filename, map_location=torch.device('cpu')))
        self.target_model.load_state_dict(self.model.state_dict())
        print(f"Model {filename} loaded successfully.")


def main():
    final_results = dict()

    players = [ImageBasedAgent("A1")
        , ImageBasedAgent("A2"), ImageBasedAgent("A3"), ImageBasedAgent("A4")
               ]

    for player in players:
     filename = "udalo_sie_10.pt"#"model_ep_7_nowe_4.pt"#"model_ep_5_nowe_3.pt"#"model_ep_10_nowe_2.pt" #"model_ep_209_nowe.pt"
#     player.load_model(filename)

    for p in players:
        final_results[p.get_name()] = 0

    perm = permutations(players)

    for p in perm:
        print(p)
        game = Game(WIDTH, HEIGHT, FPS)

        for player in p:
            if isinstance(player, ImageBasedAgent):
                player.game = game
            game.add_car(player)

        temp_rank = game.run()

        points = len(players)

        for tr in temp_rank:
            for t in tr:
                final_results[t] += points
            points -= 1

    for player in p:
        player.update_model()
        player.save_model("udalo_sie_xx.pt")

    print(final_results)


main()