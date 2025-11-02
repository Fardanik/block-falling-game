'''
Filename: main.py
Daniel Ismailov 24.06.2006
Game of falling block
'''
# main.py

import json
import os
import random
import webbrowser
from tkinter import (
    Button,
    Canvas,
    Label,
    PhotoImage,
    Tk,
    Toplevel,
    messagebox,
    simpledialog,
)

from player import Player
from platform import Platform
from settings import *


class GameApp:
    """Main application class for the Falling Game."""

    def __init__(self, root):
        """Initialize the game application."""
        self.root = root
        self.root.title("Falling Game")
        self.root.resizable(False, False)

        # Create canvas without background color
        self.canvas = Canvas(self.root, width=WINDOW_WIDTH, height=WINDOW_HEIGHT)
        self.canvas.pack()

        # Initialize default control keys
        self.left_key = "left"
        self.right_key = "right"

        # Initialize game state
        self.game_running = False
        self.game_paused = False
        self.left_pressed = False
        self.right_pressed = False

        # Initialize game loop identifier
        self.game_loop_id = None

        # Initialize attributes for buttons and labels
        self.start_button = None
        self.menu_settings_button = None
        self.exit_button = None
        self.settings_button = None
        self.save_button = None
        self.load_button = None
        self.main_menu_button = None
        self.restart_button = None
        self.pause_text = None

        # Game over flag
        self.game_over_flag = False

        # Path to desktop image for "Boss Key"
        self.desktop_image_path = 'desktop.png'
        self.desktop_image = None  # Will be loaded later
        self.boss_key_active = False

        # Save previous window state
        self.previous_state = {}

        # Load background image
        try:
            self.background_image = PhotoImage(file='background.png')
            print("Background image loaded successfully.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load background image: {e}")
            self.background_image = None

        # Load high scores
        self.load_high_scores()

        # Show main menu
        self.show_main_menu()

        # Bind keys
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.root.bind("<Escape>", self.toggle_pause)
        self.root.bind("<r>", self.restart_game_key)

        # Bind "Boss Key"
        self.root.bind("<F1>", self.toggle_boss_key)

        self.konami_code = [
            'up', 'up', 'down', 'down', 'left',
            'right', 'left', 'right', 'b', 'a'
        ]
        self.key_buffer = []

    def load_high_scores(self):
        """Load high scores from a file."""
        self.high_scores = []
        if os.path.exists('scores.txt'):
            with open('scores.txt', 'r') as file:
                for line in file:
                    name, score = line.strip().split(',')
                    self.high_scores.append((name, int(score)))
        else:
            # Initialize empty high scores list
            self.high_scores = []

    def save_high_scores(self):
        """Save high scores to a file."""
        with open('scores.txt', 'w') as file:
            for name, score in self.high_scores:
                file.write(f'{name},{score}\n')

    def is_high_score(self, score):
        """Check if the current score is a high score.

        Args:
            score (int): The current player's score.

        Returns:
            bool: True if it's a high score, False otherwise.
        """
        # If less than 5 high scores, current score is a high score
        if len(self.high_scores) < 5:
            return True
        # Compare with the lowest high score
        lowest_score = min(self.high_scores, key=lambda x: x[1])[1]
        return score > lowest_score

    def ask_player_name(self):
        """Prompt the player to enter their name for the high score."""
        name = simpledialog.askstring(
            "New High Score!",
            "You set a new high score!\nEnter your name:",
            parent=self.root
        )
        if not name:
            name = "Anonymous"
        self.high_scores.append((name, self.score))
        # Sort high scores in descending order
        self.high_scores.sort(key=lambda x: x[1], reverse=True)
        # Keep only top 5 high scores
        self.high_scores = self.high_scores[:5]
        # Save updated high scores to file
        self.save_high_scores()
        # Display high scores
        self.show_high_scores()

    def show_high_scores(self):
        """Display the high scores on the canvas."""
        # Clear previous high scores display, if any
        self.canvas.delete("high_scores")

        y_position = WINDOW_HEIGHT / 2 - 150
        self.canvas.create_text(
            WINDOW_WIDTH / 2,
            y_position,
            text="High Scores",
            fill="white",
            font=("Arial", 20),
            tags="high_scores"
        )
        y_position += 30
        for i, (name, score) in enumerate(self.high_scores, start=1):
            self.canvas.create_text(
                WINDOW_WIDTH / 2,
                y_position,
                text=f"{i}. {name}: {score}",
                fill="white",
                font=("Arial", 16),
                tags="high_scores"
            )
            y_position += 30

    def show_main_menu(self):
        """Display the main menu."""
        # Clear canvas
        self.canvas.delete("all")

        # Display background image, if loaded
        if self.background_image:
            self.canvas.create_image(
                0, 0, anchor='nw', image=self.background_image
            )
            self.canvas.image = self.background_image  # Keep a reference to the image

        # Display game title
        self.canvas.create_text(
            WINDOW_WIDTH / 2,
            100,
            text="Falling Game",
            fill="white",
            font=("Arial", 36)
        )

        # Display high scores
        y_position = 160  # Starting Y position for high scores
        self.canvas.create_text(
            WINDOW_WIDTH / 2,
            y_position,
            text="High Scores",
            fill="white",
            font=("Arial", 24)
        )
        y_position += 30
        for i, (name, score) in enumerate(self.high_scores, start=1):
            self.canvas.create_text(
                WINDOW_WIDTH / 2,
                y_position,
                text=f"{i}. {name}: {score}",
                fill="white",
                font=("Arial", 16)
            )
            y_position += 25

        # Place buttons below high scores
        button_y_start = y_position + 30  # Starting Y position for buttons

        # Create "Start Game" button
        self.start_button = Button(
            self.root, text="Start Game", command=self.start_game, font=("Arial", 16)
        )
        self.start_button.place(x=WINDOW_WIDTH / 2 - 60, y=button_y_start)

        # Create "Settings" button
        self.menu_settings_button = Button(
            self.root,
            text="Settings",
            command=self.open_settings_from_menu,
            font=("Arial", 16)
        )
        self.menu_settings_button.place(
            x=WINDOW_WIDTH / 2 - 60,
            y=button_y_start + 40
        )

        # Create "Exit" button
        self.exit_button = Button(
            self.root, text="Exit", command=self.exit_game, font=("Arial", 16)
        )
        self.exit_button.place(x=WINDOW_WIDTH / 2 - 60, y=button_y_start + 80)

    def exit_game(self):
        """Exit the game after confirmation."""
        if messagebox.askyesno("Exit", "Do you really want to exit the game?"):
            self.root.quit()

    def start_game(self):
        """Start the game."""
        # Remove menu buttons
        for button in [self.start_button, self.menu_settings_button, self.exit_button]:
            if button:
                button.destroy()
        self.start_button = None
        self.menu_settings_button = None
        self.exit_button = None

        # Clear canvas
        self.canvas.delete("all")

        # Cancel previous scheduled game loop call
        if self.game_loop_id is not None:
            self.root.after_cancel(self.game_loop_id)
            self.game_loop_id = None

        # Reset game over flag
        self.game_over_flag = False

        # Set up game
        self.setup_game()

        # Set game running flag
        self.game_running = True

        # Start game loop and save its identifier
        self.game_loop_id = self.root.after(FRAME_RATE, self.game_loop)

    def setup_game(self):
        """Set up the game before starting."""
        # Clear canvas
        self.canvas.delete("all")

        # Display background image, if loaded
        if self.background_image:
            self.canvas.create_image(
                0, 0, anchor='nw', image=self.background_image
            )
            self.canvas.image = self.background_image  # Keep a reference to the image

        # Reset game state
        self.left_pressed = False
        self.right_pressed = False
        self.score = 0
        self.platform_speed = PLATFORM_SPEED
        self.platforms = []

        # Create player
        self.player = Player(
            canvas=self.canvas,
            x=PLAYER_START_X,
            y=PLAYER_START_Y
        )

        # Create first platform
        self.create_platform(y=WINDOW_HEIGHT - 100)

        # Display score
        self.score_text = self.canvas.create_text(
            SCORE_POSITION[0],
            SCORE_POSITION[1],
            text=" Score: 0",
            fill="white",
            font=FONT
        )

    def open_settings_from_menu(self):
        """Open settings from the main menu."""
        self.open_settings_from_menu_flag = True
        self.open_settings()

    def open_settings(self):
        """Open the settings window."""
        self.settings_window = Toplevel(self.root)
        self.settings_window.title("Settings")
        self.settings_window.grab_set()  # Blocks the main window

        # Button to configure controls
        controls_button = Button(
            self.settings_window,
            text="Configure Controls",
            command=self.configure_controls
        )
        controls_button.pack(pady=10)

        # Button to close settings window
        close_button = Button(
            self.settings_window,
            text="Close",
            command=self.settings_window.destroy
        )
        close_button.pack(pady=10)

    def close_settings(self):
        """Close the settings window."""
        self.settings_window.destroy()
        # Game remains paused, buttons stay in place

    def configure_controls(self):
        """Configure the control keys."""
        message = (
            "Enter the names of the keys for control.\n"
            "Examples: 'a', 'd', 'left', 'right', 'space', 'w', 's'."
        )
        messagebox.showinfo("Information", message, parent=self.settings_window)

        # Ask user for new keys
        new_left_key = simpledialog.askstring(
            "Settings",
            f"Current left key: {self.left_key}\nEnter new left key:",
            parent=self.settings_window
        )
        if new_left_key:
            self.left_key = new_left_key.strip().lower()

        new_right_key = simpledialog.askstring(
            "Settings",
            f"Current right key: {self.right_key}\nEnter new right key:",
            parent=self.settings_window
        )
        if new_right_key:
            self.right_key = new_right_key.strip().lower()

    def on_key_press(self, event):
        """Handle key press events.

        Args:
            event: The key press event.
        """
        keysym = event.keysym.lower()

        # Add key to buffer before any other processing
        self.key_buffer.append(keysym)
        # Limit buffer size to Konami Code length
        if len(self.key_buffer) > len(self.konami_code):
            self.key_buffer.pop(0)
        # Check if buffer matches Konami Code
        if self.key_buffer == self.konami_code:
            self.activate_konami_cheat()
            self.key_buffer = []  # Clear buffer after activation

        # Process control keys
        if keysym == self.left_key:
            self.left_pressed = True
        elif keysym == self.right_key:
            self.right_pressed = True
        elif keysym == '0':
            self.activate_score_cheat()

    def on_key_release(self, event):
        """Handle key release events.

        Args:
            event: The key release event.
        """
        keysym = event.keysym.lower()
        if keysym == self.left_key:
            self.left_pressed = False
        elif keysym == self.right_key:
            self.right_pressed = False

    def toggle_pause(self, event=None):
        """Toggle the game pause state."""
        if self.game_running:
            self.game_paused = not self.game_paused
            if self.game_paused:
                # Game is paused
                self.pause_text = self.canvas.create_text(
                    WINDOW_WIDTH / 2,
                    WINDOW_HEIGHT / 2 - 60,
                    text="Paused",
                    fill="white",
                    font=("Arial", 24)
                )

                # Create buttons during pause
                self.settings_button = Button(
                    self.root,
                    text="Settings",
                    command=self.open_settings
                )
                self.settings_button.place(
                    x=WINDOW_WIDTH / 2 - 50,
                    y=WINDOW_HEIGHT / 2 - 20
                )

                self.save_button = Button(
                    self.root,
                    text="Save",
                    command=self.save_game
                )
                self.save_button.place(
                    x=WINDOW_WIDTH / 2 - 50,
                    y=WINDOW_HEIGHT / 2 + 20
                )

                self.load_button = Button(
                    self.root,
                    text="Load",
                    command=self.load_game
                )
                self.load_button.place(
                    x=WINDOW_WIDTH / 2 - 50,
                    y=WINDOW_HEIGHT / 2 + 60
                )
            else:
                # Resume game
                if self.pause_text is not None:
                    self.canvas.delete(self.pause_text)
                    self.pause_text = None

                # Remove buttons when resuming game
                for widget in [self.settings_button, self.save_button, self.load_button]:
                    if widget:
                        widget.destroy()
                self.settings_button = None
                self.save_button = None
                self.load_button = None

    def game_loop(self):
        """Main game loop."""
        if self.game_running:
            if not self.game_paused:
                self.move_player()
                self.check_collisions()
                self.move_platforms()
                self.generate_platforms()
            # Schedule next game loop call and save its identifier
            self.game_loop_id = self.root.after(FRAME_RATE, self.game_loop)
        else:
            # Game not running, do not schedule next call
            self.game_loop_id = None

    def move_player(self):
        """Move the player based on input and physics."""
        # Horizontal movement
        if self.left_pressed:
            self.player.move_horizontal(-1)
        if self.right_pressed:
            self.player.move_horizontal(1)

        # Apply gravity
        self.player.apply_gravity()

        # Vertical movement
        if self.player.on_platform:
            self.player.move_with_platform(self.platform_speed)
        else:
            self.player.move_vertical()

        # Check if player is out of bounds
        player_coords = self.player.get_coords()
        if player_coords[3] >= WINDOW_HEIGHT or player_coords[1] <= 0:
            self.game_over()

    def move_platforms(self):
        """Move the platforms and handle their lifecycle."""
        # Increase platform speed as score increases
        self.platform_speed = PLATFORM_SPEED + self.score * 0.1
        max_platform_speed = 15  # Maximum platform speed
        if self.platform_speed > max_platform_speed:
            self.platform_speed = max_platform_speed

        for platform in self.platforms:
            platform.move(0, -self.platform_speed)

        # Remove platforms that are out of bounds
        for platform in self.platforms[:]:
            platform_coords = platform.get_coords()
            if platform_coords[3] < 0:
                platform.delete()
                self.platforms.remove(platform)

    def check_collisions(self):
        """Check for collisions between the player and platforms."""
        self.player.on_platform = False  # Reset flag

        player_coords = self.player.get_coords()
        player_bottom = player_coords[3]

        for platform in self.platforms:
            platform_coords = platform.get_coords()
            if self.is_colliding(player_coords, platform_coords):
                self.player.on_platform = True
                # Align player on platform
                delta_y = platform_coords[1] - player_bottom
                self.canvas.move(self.player.id, 0, delta_y)
                break  # Exit loop after first collision

            # Check if platform has been passed
            if not platform.counted and platform_coords[3] < player_bottom:
                self.score += 1
                self.canvas.itemconfigure(
                    self.score_text, text=f" Score: {self.score}"
                )
                platform.counted = True

    def is_colliding(self, player_coords, platform_coords):
        """Determine if the player is colliding with a platform.

        Args:
            player_coords (list): Coordinates of the player.
            platform_coords (list): Coordinates of the platform.

        Returns:
            bool: True if colliding, False otherwise.
        """
        # Check horizontal overlap
        if (
            player_coords[2] > platform_coords[0]
            and player_coords[0] < platform_coords[2]
        ):
            # Check vertical overlap
            if (
                abs(player_coords[3] - platform_coords[1]) <= 8
                and self.player.velocity_y >= 0
            ):
                return True
        return False

    def generate_platforms(self):
        """Generate new platforms as needed."""
        # Create new platforms
        if (
            not self.platforms
            or self.platforms[-1].get_coords()[1] < WINDOW_HEIGHT - 150
        ):
            self.create_platform(y=WINDOW_HEIGHT)

    def create_platform(self, y):
        """Create a new platform with a hole at a given height.

        Args:
            y (int): The vertical position to create the platform.
        """
        hole_position = random.randint(MIN_HOLE_POSITION, MAX_HOLE_POSITION)
        # Left part of the platform
        left_platform = Platform(
            canvas=self.canvas,
            x1=0,
            y1=y,
            x2=hole_position,
            y2=y + PLATFORM_HEIGHT
        )
        # Right part of the platform
        right_platform = Platform(
            canvas=self.canvas,
            x1=hole_position + HOLE_WIDTH,
            y1=y,
            x2=WINDOW_WIDTH,
            y2=y + PLATFORM_HEIGHT
        )
        # Add platforms to the list
        self.platforms.append(left_platform)
        self.platforms.append(right_platform)

    def game_over(self):
        """Handle game over logic."""
        self.game_running = False
        self.game_over_flag = True  # Set game over flag

        # Cancel scheduled game loop call
        if self.game_loop_id is not None:
            self.root.after_cancel(self.game_loop_id)
            self.game_loop_id = None

        # Display "Game Over" text
        self.canvas.create_text(
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 - 220,
            text="Game Over!",
            fill="white",
            font=("Arial", 24)
        )

        # Check if current score is a high score
        if self.is_high_score(self.score):
            self.ask_player_name()
        else:
            self.show_high_scores()

        # Add "Main Menu" and "Play Again" buttons
        self.main_menu_button = Button(
            self.root,
            text="Main Menu",
            command=self.return_to_main_menu,
            font=("Arial", 16)
        )
        self.main_menu_button.place(
            x=WINDOW_WIDTH / 2 - 60,
            y=WINDOW_HEIGHT / 2 + 70
        )

        self.restart_button = Button(
            self.root,
            text="Play Again",
            command=self.restart_game,
            font=("Arial", 16)
        )
        self.restart_button.place(
            x=WINDOW_WIDTH / 2 - 60,
            y=WINDOW_HEIGHT / 2 + 110
        )

    def return_to_main_menu(self):
        """Return to the main menu."""
        # Remove buttons
        for widget in [
            self.main_menu_button,
            self.restart_button,
            self.settings_button,
            self.save_button,
            self.load_button
        ]:
            if widget:
                widget.destroy()
        self.main_menu_button = None
        self.restart_button = None
        self.settings_button = None
        self.save_button = None
        self.load_button = None

        # Clear canvas
        self.canvas.delete("all")

        # Go to main menu
        self.show_main_menu()

    def restart_game(self):
        """Restart the game."""
        # Stop game loop
        self.game_running = False
        self.game_paused = False

        # Cancel previous scheduled game loop call
        if self.game_loop_id is not None:
            self.root.after_cancel(self.game_loop_id)
            self.game_loop_id = None

        # Remove any possible buttons and elements
        for widget in [
            self.main_menu_button,
            self.restart_button,
            self.settings_button,
            self.save_button,
            self.load_button
        ]:
            if widget:
                widget.destroy()
        self.main_menu_button = None
        self.restart_button = None
        self.settings_button = None
        self.save_button = None
        self.load_button = None

        # Remove "Pause" text if it exists
        if self.pause_text is not None:
            self.canvas.delete(self.pause_text)
            self.pause_text = None

        # Clear canvas
        self.canvas.delete("all")

        # Reset game over flag
        self.game_over_flag = False

        # Start new game
        self.setup_game()

        # Set game running flag
        self.game_running = True

        # Start game loop and save its identifier
        self.game_loop_id = self.root.after(FRAME_RATE, self.game_loop)

    def restart_game_key(self, event):
        """Restart the game when a key is pressed.

        Args:
            event: The key press event.
        """
        # Restart game only if game is running or over
        if self.game_running or self.game_over_flag:
            self.restart_game()

    def save_game(self):
        """Save the current game state."""
        if self.game_running:
            save_data = {
                "player": self.player.get_coords(),  # Player coordinates
                "score": self.score,  # Current score
                "platforms": [
                    platform.get_coords() for platform in self.platforms
                ]  # Platform coordinates
            }
            with open("save_data.json", "w") as file:
                json.dump(save_data, file)
            messagebox.showinfo("Save", "Game progress saved!")
        else:
            messagebox.showwarning("Save", "Game is not running.")

    def load_game(self):
        """Load a saved game state."""
        if self.game_running:
            try:
                with open("save_data.json", "r") as file:
                    save_data = json.load(file)

                # Clear current platforms
                for platform in self.platforms:
                    platform.delete()
                self.platforms = []

                # Restore player
                player_coords = save_data["player"]
                # For image items, coords expects x and y positions
                self.canvas.coords(self.player.id, player_coords[0], player_coords[1])

                # Restore score
                self.score = save_data["score"]
                self.canvas.itemconfigure(
                    self.score_text, text=f" Score: {self.score}"
                )

                # Restore platforms
                for platform_coords in save_data["platforms"]:
                    platform = Platform(
                        canvas=self.canvas,
                        x1=platform_coords[0],
                        y1=platform_coords[1],
                        x2=platform_coords[2],
                        y2=platform_coords[3]
                    )
                    self.platforms.append(platform)

                messagebox.showinfo("Load", "Game progress loaded!")
            except FileNotFoundError:
                messagebox.showwarning("Error", "Save not found.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load game: {e}")
        else:
            messagebox.showwarning("Load", "Game is not running.")


    def activate_score_cheat(self):
        """Activate cheat to increase the score."""
        # Add points to score
        self.score += 20  # You can change to any number
        self.canvas.itemconfigure(
            self.score_text, text=f" Score: {self.score}"
        )

    def activate_konami_cheat(self):
        """Activate the Konami Code cheat."""
        if not self.game_paused:
            self.toggle_pause()
        messagebox.showinfo("Cheat Activated", "Opening Cheats!")
        webbrowser.open("https://www.youtube.com/watch?v=xvFZjo5PgG0")

    def toggle_boss_key(self, event=None):
        """Toggle the 'Boss Key' to hide the game."""
        if not self.boss_key_active:
            # Activate "Boss Key"

            # Save current window state
            self.previous_state = {
                'geometry': self.root.geometry(),
                'fullscreen': self.root.attributes("-fullscreen")
            }

            # Enter fullscreen mode
            self.root.attributes("-fullscreen", True)

            # Hide all widgets
            self.canvas.pack_forget()
            for button in [
                self.start_button,
                self.menu_settings_button,
                self.exit_button,
                self.main_menu_button,
                self.restart_button,
                self.settings_button,
                self.save_button,
                self.load_button
            ]:
                if button:
                    button.place_forget()

            # Pause game if running and not paused
            if self.game_running and not self.game_paused:
                self.toggle_pause()

            # Load desktop image if not loaded
            if not self.desktop_image:
                try:
                    self.desktop_image = PhotoImage(file=self.desktop_image_path)
                except Exception as e:
                    messagebox.showerror(
                        "Error",
                        f"Failed to load image for 'Boss Key': {e}"
                    )
                    return

            # Display image
            self.boss_key_label = Label(self.root, image=self.desktop_image)
            self.boss_key_label.pack(expand=True, fill='both')

            self.boss_key_active = True
        else:
            # Deactivate "Boss Key"

            # Remove desktop image
            self.boss_key_label.destroy()

            # Restore widgets
            self.canvas.pack()
            if self.start_button:
                self.start_button.place(x=WINDOW_WIDTH / 2 - 60, y=300)
            if self.menu_settings_button:
                self.menu_settings_button.place(x=WINDOW_WIDTH / 2 - 60, y=340)
            if self.exit_button:
                self.exit_button.place(x=WINDOW_WIDTH / 2 - 60, y=380)
            if self.main_menu_button:
                self.main_menu_button.place(
                    x=WINDOW_WIDTH / 2 - 60, y=WINDOW_HEIGHT / 2 + 70
                )
            if self.restart_button:
                self.restart_button.place(
                    x=WINDOW_WIDTH / 2 - 60, y=WINDOW_HEIGHT / 2 + 110
                )

            # Exit fullscreen mode
            self.root.attributes("-fullscreen", self.previous_state['fullscreen'])
            self.root.geometry(self.previous_state['geometry'])

            # Resume game if it was paused due to "Boss Key"
            if self.game_running and self.game_paused:
                self.toggle_pause()

            self.boss_key_active = False


if __name__ == "__main__":
    root = Tk()
    app = GameApp(root)
    root.mainloop()
