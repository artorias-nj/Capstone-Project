from tkinter import *
import random
from tkinter import messagebox
import csv
import os

class Battleship:
    def __init__(self, name, size):
        self.name=name
        self.size=size
        self.status=True
        self.life=size
        self.location=[]
    
    def hit(self):
        self.life-=1
        if self.life==0:
            self.status=False

to_number = {chr(i + 97): i for i in range(10)}
to_letter = {v: k for k, v in to_number.items()}

class Board:
    def __init__(self, labels):
        self.size = 10
        self.grid = [["unknown" for i in range(self.size)] for j in range(self.size)]
        self.labels = labels
        
    def hit(self, square):
        l, n=self.parse(square)
        self.grid[l][n]="hit"
        
    def miss(self, square):
        l, n=self.parse(square)
        self.grid[l][n]="miss"
    
    def parse(self, square):
        row=square[0]
        row=int(to_number[row])
        col=int(square[1:])-1
        return row, col
    
    def to_gray(self, square):
        l, n=self.parse(square)
        self.grid[l][n]="player_ship"
    
    def update_display(self, row, col):
        state = self.grid[row][col]
        if state == "hit":
            color = "red"
        elif state == "miss":
            color = "white"
        elif state == "unknown":
            color = "blue"
        elif state == "player_ship":
            color = "gray"
        self.labels[row][col].config(bg=color)
    
    def reset(self):
        for x in range(self.size):
            for y in range(self.size):
                self.grid[x][y] = "unknown"
                self.update_display(x, y)

class Game:
    def __init__(self):
        self.turn=1
        self.comp_turn=False
        self.did_comp_win=None
        self.player_shots=[]
        self.comp_shots=[]
        self.comp_hits=0
        self.comp_misses=0
        self.player_hits=0
        self.player_misses=0
        self.comp_sink_ship=True
        self.likelihood_grid=[
            [10,15,19,21,22,22,21,19,15,10],
            [15,20,24,26,27,27,26,24,20,15],
            [19,24,28,30,31,31,30,28,24,19],
            [21,26,30,32,33,33,32,30,26,21],
            [22,27,31,33,34,34,33,31,27,22],
            [22,27,31,33,34,34,33,31,27,22],
            [21,26,30,32,33,33,32,30,26,21],
            [19,24,28,30,31,31,30,28,24,19],
            [15,20,24,26,27,27,26,24,20,15],
            [10,15,19,21,22,22,21,19,15,10]]


def correct_length(ship, expected):
    return len(ship) == expected

def is_a_hit(game, square, board):
    if game.comp_turn:
        fleet = [player_ac, player_bat, player_des, player_sub, player_pb]
    else:
        fleet = [comp_ac, comp_bat, comp_des, comp_sub, comp_pb]
    for ship in fleet:
        if square in ship.location:
            board.hit(square)
            ship.hit()
            return True
    board.miss(square)
    return False

def player_input(game, board, square, c_board):
    fleet_comp = [comp_ac, comp_bat, comp_des, comp_sub, comp_pb]
    fleet_player= [player_ac, player_bat, player_des, player_sub, player_pb]
    if game is None:
        interface.delete("1.0", "end")
        interface.insert("1.0", "Start a new game first!")
        return
    if game.did_comp_win is not None:
        interface.delete("1.0", "end")
        interface.insert("1.0", "Start a new game first!")
        return
    if square in game.player_shots:
        interface.delete("1.0", "end")
        interface.insert("1.0", "You have already guessed there")
        return
    game.player_shots.append(square)
    if is_a_hit(game, square, board):
        game.player_hits+=1
        for ship in fleet_comp:
            if ship.life==0:
                interface.delete("1.0", "end")
                interface.insert("1.0", "Hit! The "+ship.name+" has been sunk!")
                ship.life-=1
                break
            else:
                interface.delete("1.0", "end")
                interface.insert("1.0", "Hit!")
        
    else:
        interface.delete("1.0", "end")
        interface.insert("1.0", "Miss!")
        game.player_misses+=1
    r, c=board.parse(square)
    board.update_display(r, c)
    temp=0
    for ship in fleet_comp:
        if not ship.status:
            temp+=1
        if temp==5:
            game.did_comp_win=False
            game_over(game)
            return
    game.comp_turn=True
    battleship_probability(game, c_board)
    temp=0
    for ship in fleet_player:
        if not ship.status:
            temp+=1
        if temp==5:
            game.did_comp_win=True
            game_over(game)
            return
    game.comp_turn=False
    game.turn+=1

def random_for_testing(game, board):
    row=None
    col=None
    square=None
    i=True
    while i:
        row=random.randint(0, 9)
        row=to_letter[row]
        col=random.randint(0, 9)
        square=row+str(col+1)
        if square not in game.comp_shots:
            i=False
    game.comp_shots.append(square)
    if is_a_hit(game, square, board):
        game.comp_hits+=1
    else:
        game.comp_misses+=1
    row=to_number[row]
    board.update_display(row, col)

def calculate_probability(ac, bat, des, sub, pb, board):
    pb_grid=[[0 for _ in range(10)] for _ in range(10)]
    three_grid=[[0 for _ in range(10)] for _ in range(10)]
    bat_grid=[[0 for _ in range(10)] for _ in range(10)]
    ac_grid=[[0 for _ in range(10)] for _ in range(10)]
    likelihood_grid=[[0 for _ in range(10)] for _ in range(10)]
    if pb:
        for r in range(10):
            for c in range(9):
                if board.grid[r][c]!="miss":
                    if board.grid[r][c+1]!="miss":
                        if board.grid[r][c]!="hit":
                            pb_grid[r][c]+=1
                        if board.grid[r][c+1]!="hit":
                            pb_grid[r][c+1]+=1
        for r in range(9):
            for c in range(10):
                if board.grid[r][c]!="miss":
                    if board.grid[r+1][c]!="miss":
                        if board.grid[r][c]!="hit":
                            pb_grid[r][c]+=1
                        if board.grid[r+1][c]!="hit":
                            pb_grid[r+1][c]+=1
        
    if sub or des:
        for r in range(10):
            for c in range(8):
                if board.grid[r][c]!="miss":
                    if board.grid[r][c+1]!="miss":
                        if board.grid[r][c+2]!="miss":
                            if board.grid[r][c]!="hit":
                                three_grid[r][c]+=1
                            if board.grid[r][c+1]!="hit":
                                three_grid[r][c+1]+=1
                            if board.grid[r][c+2]!="hit":
                                three_grid[r][c+2]+=1
        for r in range(8):
            for c in range(10):
                if board.grid[r][c]!="miss":
                    if board.grid[r+1][c]!="miss":
                        if board.grid[r+2][c]!="miss":
                            if board.grid[r][c]!="hit":
                                three_grid[r][c]+=1
                            if board.grid[r+1][c]!="hit":
                                three_grid[r+1][c]+=1
                            if board.grid[r+2][c]!="hit":
                                three_grid[r+2][c]+=1
        if sub and des:
            for r in range(10):
                for c in range(10):
                    three_grid[r][c]*=2
    if bat:
        for r in range(10):
            for c in range(7):
                if board.grid[r][c]!="miss":
                    if board.grid[r][c+1]!="miss":
                        if board.grid[r][c+2]!="miss":
                            if board.grid[r][c+3]!="miss":
                                if board.grid[r][c]!="hit":
                                    bat_grid[r][c]+=1
                                if board.grid[r][c+1]!="hit":
                                    bat_grid[r][c+1]+=1
                                if board.grid[r][c+2]!="hit":
                                    bat_grid[r][c+2]+=1
                                if board.grid[r][c+3]!="hit":
                                    bat_grid[r][c+3]+=1
        for r in range(7):
            for c in range(10):
                if board.grid[r][c]!="miss":
                    if board.grid[r+1][c]!="miss":
                        if board.grid[r+2][c]!="miss":
                            if board.grid[r+3][c]!="miss":
                                if board.grid[r][c]!="hit":
                                    bat_grid[r][c]+=1
                                if board.grid[r+1][c]!="hit":
                                    bat_grid[r+1][c]+=1
                                if board.grid[r+2][c]!="hit":
                                    bat_grid[r+2][c]+=1 
                                if board.grid[r+3][c]!="hit":
                                    bat_grid[r+3][c]+=1
        
    if ac:
        for r in range(10):
            for c in range(6):
                if board.grid[r][c]!="miss":
                    if board.grid[r][c+1]!="miss":
                        if board.grid[r][c+2]!="miss":
                            if board.grid[r][c+3]!="miss":
                                if board.grid[r][c+4]!="miss":
                                    if board.grid[r][c]!="hit":
                                        ac_grid[r][c]+=1
                                    if board.grid[r][c+1]!="hit":
                                        ac_grid[r][c+1]+=1
                                    if board.grid[r][c+2]!="hit":
                                        ac_grid[r][c+2]+=1
                                    if board.grid[r][c+3]!="hit":
                                        ac_grid[r][c+3]+=1
                                    if board.grid[r][c+4]!="hit":
                                        ac_grid[r][c+4]+=1
        for r in range(6):
            for c in range(10):
                if board.grid[r][c]!="miss":
                    if board.grid[r+1][c]!="miss":
                        if board.grid[r+2][c]!="miss":
                            if board.grid[r+3][c]!="miss":
                                if board.grid[r+4][c]!="miss":
                                    if board.grid[r][c]!="hit":
                                        ac_grid[r][c]+=1
                                    if board.grid[r+1][c]!="hit":
                                        ac_grid[r+1][c]+=1
                                    if board.grid[r+2][c]!="hit":
                                        ac_grid[r+2][c]+=1 
                                    if board.grid[r+3][c]!="hit":
                                        ac_grid[r+3][c]+=1
                                    if board.grid[r+4][c]!="hit":
                                        ac_grid[r+4][c]+=1
        
    for r in range(10):
        for c in range(10):
            likelihood_grid[r][c]=pb_grid[r][c]+three_grid[r][c]+bat_grid[r][c]+ac_grid[r][c]
    return likelihood_grid

def in_bounds(r, c):
    return 0 <= r < 10 and 0 <= c < 10

def battleship_probability(game, board):
    row=None
    col=None
    square=None
    if game.comp_sink_ship:
        if game.turn>1:
            game.likelihood_grid=calculate_probability(player_ac.status, player_bat.status, player_des.status, player_sub.status, player_pb.status, board)
        likelihood_grid=game.likelihood_grid
        m=[]
        max_val=-1
        for r in range(10):
            for c in range(10):
                if likelihood_grid[r][c] > max_val:
                    max_val = likelihood_grid[r][c]
                    m = [[r, c]]
                elif likelihood_grid[r][c] == max_val:
                    m.append([r, c])
        m = [pos for pos in m if (to_letter[pos[0]] + str(pos[1]+1)) not in game.comp_shots]
        if not m:
            return battleship_probability(game, board)
        if len(m)>1:
            x=random.randint(0, (len(m)-1))
            row=m[x][0]
            row=to_letter[row]
            col=m[x][1]
            square=row+str(col+1)
        else:
            row=m[0][0]
            row=to_letter[row]
            col=m[0][1]
            square=row+str(col+1)
    else:
        ship=game.comp_shots[::-1]
        ship = [s for s in ship 
        if board.grid[to_number[s[0]]][int(s[1:]) - 1] == "hit"]
        connected = [ship[0]]
        for s in ship[1:]:
            r1 = to_number[connected[-1][0]]
            c1 = int(connected[-1][1:]) - 1
            r2 = to_number[s[0]]
            c2 = int(s[1:]) - 1
            if abs(r1 - r2) + abs(c1 - c2) == 1:
                connected.append(s)
            else:
                break
        ship = connected
        if len(ship) == 0:
            return battleship_probability(game, board)
        if len(ship)==1:
            row=ship[0][0]
            col=int(ship[0][1:])-1
            row=to_number[row]
            p=[]
            if in_bounds(row+1, col):
                p.append([game.likelihood_grid[row+1][col], row+1, col])
            if in_bounds(row-1, col):
                p.append([game.likelihood_grid[row-1][col],row-1,col])
            if in_bounds(row, col+1):
                p.append([game.likelihood_grid[row][col+1],row,col+1])
            if in_bounds(row, col-1):
                p.append([game.likelihood_grid[row][col-1],row,col-1])
            max_val=-1
            best=[]
            for val, r, c in p:
                if val > max_val:
                    max_val=val
                    best=[(r, c)]
                elif val==max_val:
                    best.append((r, c))
            best = [(r, c) for r, c in best if board.grid[r][c]=="unknown" or board.grid[r][c]=="player_ship"]
            if not best:
                return battleship_probability(game, board)
            row, col = random.choice(best)
            row = to_letter[row]
            square = row + str(col+1)
        elif len(ship)>1:
            s1=ship[0]
            s2=ship[1]
            s1_r=to_number[s1[0]]
            s1_c=int(s1[1:])-1
            s2_r=to_number[s2[0]]
            s2_c=int(s2[1:])-1
            if s1_r == s2_r:
                diff_r = 0
                diff_c = 1
            else:
                diff_r = 1
                diff_c = 0
            if diff_r != 0:
                diff_r = int(diff_r / abs(diff_r))
            if diff_c != 0:
                diff_c = int(diff_c / abs(diff_c))
            options = []
            last = ship[-1]
            lr = to_number[last[0]]
            lc = int(last[1:]) - 1
            for step in range(1, 5):
                nr = lr + diff_r * step
                nc = lc + diff_c * step
                if not in_bounds(nr, nc):
                    break
                if board.grid[nr][nc] == "miss":
                    break 
                if board.grid[nr][nc] in ["unknown", "player_ship"]:
                    options.append((nr, nc))
                    break  
            first = ship[0]
            fr = to_number[first[0]]
            fc = int(first[1:]) - 1
            for step in range(1, 5):
                nr = fr - diff_r * step
                nc = fc - diff_c * step
                if not in_bounds(nr, nc):
                    break
                if board.grid[nr][nc] == "miss":
                    break
                if board.grid[nr][nc] in ["unknown", "player_ship"]:
                    options.append((nr, nc))
                    break
            if not options:
                return battleship_probability(game, board)
            row, col = random.choice(options)
            row = to_letter[row]
            square = row + str(col + 1)
    r_idx = to_number[row]
    if in_bounds(r_idx, col):
        game.likelihood_grid[r_idx][col] = 0
    while square in game.comp_shots:
        return battleship_probability(game, board)
    game.comp_shots.append(square)
    if is_a_hit(game, square, board):
        game.comp_hits+=1
        fleet= [player_ac, player_bat, player_des, player_sub, player_pb]
        x=0
        for ship in fleet:
            if ship.life==0:
                ship.life-=1
                x=1
                game.comp_sink_ship=True
                break
        if x==0:
            game.comp_sink_ship=False 
    else:
        game.comp_misses+=1
    row=to_number[row]
    board.update_display(row, col)

def new_game():
    board_comp.reset()
    board_player.reset()
    
    global game, comp_ac, comp_bat, comp_des, comp_sub, comp_pb
    global player_ac, player_bat, player_des, player_sub, player_pb
    
    game=Game()
    comp_ac=Battleship("aircraft carrier", 5)
    comp_bat=Battleship("battleship", 4)
    comp_des=Battleship("destroyer", 3)
    comp_sub=Battleship("submarine", 3)
    comp_pb=Battleship("patrol boat", 2)

    player_ac=Battleship("aircraft carrier", 5)
    player_bat=Battleship("battleship", 4)
    player_des=Battleship("destroyer", 3)
    player_sub=Battleship("submarine", 3)
    player_pb=Battleship("patrol boat", 2)
    popup = Toplevel(root)
    popup.title("Place Your Ships")

    Label(popup, text="Aircraft Carrier (5 spaces, enter like a2, a3, a4, etc...):").grid(row=0, column=0)
    ac_entry = Entry(popup)
    ac_entry.grid(row=0, column=1)

    Label(popup, text="Battleship (4 spaces enter like a2, b2, c2, etc...):").grid(row=1, column=0)
    bat_entry = Entry(popup)
    bat_entry.grid(row=1, column=1)

    Label(popup, text="Destroyer (3 spaces enter like a2, a3, a4, etc...):").grid(row=2, column=0)
    des_entry = Entry(popup)
    des_entry.grid(row=2, column=1)

    Label(popup, text="Submarine (3 spaces enter like a2, b2, c2, etc...):").grid(row=3, column=0)
    sub_entry = Entry(popup)
    sub_entry.grid(row=3, column=1)

    Label(popup, text="Patrol Boat (2 spaces enter like a2, a3, a4, etc...):").grid(row=4, column=0)
    pb_entry = Entry(popup)
    pb_entry.grid(row=4, column=1)

    Button(
        popup,
        text="Submit",
        command=lambda: submit_ships(
            popup,
            ac_entry.get().strip().lower(),
            bat_entry.get().strip().lower(),
            des_entry.get().strip().lower(),
            sub_entry.get().strip().lower(),
            pb_entry.get().strip().lower()
        )
    ).grid(row=5, column=0, columnspan=2)
    
def overlap(ac, bat, des, sub, pb):
    all_squares = ac + bat + des + sub + pb
    return len(all_squares) != len(set(all_squares))

def is_straight(ship):
    rows = sorted([to_number[s[0]] for s in ship])
    cols = sorted([int(s[1:]) for s in ship])
    if len(set(rows)) == 1:
        return cols == list(range(cols[0], cols[0] + len(cols)))
    elif len(set(cols)) == 1:
        return rows == list(range(rows[0], rows[0] + len(rows)))
    return False

def submit_ships(popup, ac, bat, des, sub, pb):
    
    popup.destroy()
    
    ac=[s.strip() for s in ac.split(",")]
    bat=[s.strip() for s in bat.split(",")]
    des=[s.strip() for s in des.split(",")]
    sub=[s.strip() for s in sub.split(",")]
    pb=[s.strip() for s in pb.split(",")]
    
    player_ac.location = ac
    player_bat.location = bat
    player_des.location = des
    player_sub.location = sub
    player_pb.location = pb
    
    
    try:
        for i in ac:
            if i[0] not in to_number:
                raise ValueError
        
        for i in bat:
            if i[0] not in to_number:
                raise ValueError
        
        for i in des:
            if i[0] not in to_number:
                raise ValueError
        
        for i in sub:
            if i[0] not in to_number:
                raise ValueError
            
        for i in pb:
            if i[0] not in to_number:
                raise ValueError
    except:
        messagebox.showerror("Placement error", "Error: Something went wrong! Please try again.")
        return   
    
    if overlap(ac, bat, des, sub, pb):
        messagebox.showerror("Placement error", "Ships should not overlap!")
        return
    if not all([
        is_straight(ac),
        is_straight(bat),
        is_straight(des),
        is_straight(sub),
        is_straight(pb)
    ]):
        messagebox.showerror("Placement error", "Ships must be straight!")
        return
    
    if not all([
        correct_length(ac, 5),
        correct_length(bat, 4),
        correct_length(des, 3),
        correct_length(sub, 3),
        correct_length(pb, 2)
    ]):
        messagebox.showerror("Placement error", "Incorrect ship length!")
        return
    
        
    layout = random.choice(comp_fleet_positions)
    comp_ac.location = layout["ac"]
    comp_bat.location = layout["bat"]
    comp_des.location = layout["des"]
    comp_sub.location = layout["sub"]
    comp_pb.location = layout["pb"]
    
    for ship in [player_ac, player_bat, player_des, player_sub, player_pb]:
        for square in ship.location:
            board_player.to_gray(square)
            r, c = board_player.parse(square)
            board_player.update_display(r, c)
    
    
    interface.delete("1.0", "end")
    interface.insert("1.0", "Ships placed! Start the game!")
    
def game_over(game):
    if game.did_comp_win is None:
        return
    
    if game.did_comp_win:
        interface.delete("1.0", "end")
        interface.insert("1.0", "The computer won")
    else:
        interface.delete("1.0", "end")
        interface.insert("1.0", "You have won")
    
    filename = "Battleship.csv"
    result = "Computer" if game.did_comp_win else "Player"
    comp_accuracy= game.comp_hits/len(game.comp_shots)
    data_row = [result, 
    game.turn, 
    len(game.comp_shots), 
    game.comp_hits, 
    game.comp_misses, 
    comp_accuracy,
    game.player_hits, 
    game.player_misses,
    ",".join(player_ac.location),
    ",".join(player_bat.location),
    ",".join(player_des.location),
    ",".join(player_sub.location),
    ",".join(player_pb.location)]

    file_exists = os.path.isfile(filename)

    with open(filename, mode="a", newline="") as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(["Winner", 
            "Number of turns", 
            "Computer shots",
            "Computer hits",
            "Computer misses", 
            "Computer accuracy", 
            "Player hits", 
            "Player misses",
            "Player's aircraft carrier location",
            "Player's battleship location",
            "Player's destroyer location",
            "Player's submarine location",
            "Player's patrol boat location"])
        writer.writerow(data_row)


game=None
comp_ac=None
comp_bat=None
comp_des=None
comp_sub=None
comp_pb=None

player_ac=None
player_bat=None
player_des=None
player_sub=None
player_pb=None

comp_fleet_positions = [
    {
        "ac": ["j5","j6","j7","j8","j9"],
        "bat": ["e10","f10","g10","h10"],
        "des": ["a5","b5","c5"],
        "sub": ["e1","f1","g1"],
        "pb": ["h6","h7"]
    },
    {
        "ac": ["b6","b7","b8","b9","b10"],
        "bat": ["e6","e7","e8","e9"],
        "des": ["h8","h9","h10"],
        "sub": ["g3","h3","i3"],
        "pb": ["c3","d3"]
    },
    {
        "ac": ["c3","c4","c5","c6","c7"],
        "bat": ["f5","g5","h5","i5"],
        "des": ["a2","a3","a4"],
        "sub": ["d9","e9","f9"],
        "pb": ["e3","f3"]
    },
    {
        "ac": ["b5","b6","b7","b8","b9"],
        "bat": ["i7","i8","i9","i10"],
        "des": ["c3","d3","e3"],
        "sub": ["f5","g5","h5"],
        "pb": ["i2","j2"]
    },
    {
        "ac": ["b3","c3","d3","e3","f3"],
        "bat": ["a10","b10","c10","d10"],
        "des": ["d5","d6","d7"],
        "sub": ["f8","g8","h8"],
        "pb": ["i3","i4"]
    }
]



root=Tk()
root.title("Battleship")
screen_width=root.winfo_screenwidth()
screen_height=root.winfo_screenheight()
root.geometry(f"{screen_width}x{screen_height}")
root.configure(bg="#00BFFF")




for r in range(10):
    lbl = Label(root, text=to_letter[r].upper(), font=("Arial", 12), bg="#00BFFF")
    lbl.grid(row=r+1, column=0, padx=5)

for c in range(10):
    lbl = Label(root, text=str(c+1), font=("Arial", 12), bg="#00BFFF")
    lbl.grid(row=0, column=c+1)

labels = [[None for _ in range(10)] for _ in range(10)]
labels2 = [[None for _ in range(10)] for _ in range(10)]
board_comp = Board(labels)
board_player = Board(labels2)

for r in range(10):
    for c in range(10):
        lbl=Label(root, width=4, height=2, bg="blue", relief="solid", borderwidth=1)
        lbl.grid(row=r+1, column=c+1, padx=1, pady=1)
        labels[r][c]=lbl
        

interface=Text(root, width=50, height=10)
interface.grid(row=1, column=11, rowspan=5, columnspan=5)

frame = Frame(root)
frame.grid(row=12, column=11, columnspan=6)
frame.configure(bg="#00BFFF")

entry=Entry(frame, font=("Arial", 14))
entry.grid(row=0, column=0, columnspan=5, pady=10)

submit=Button(frame, text="Fire!", command=lambda:player_input(game, board_comp, entry.get().strip().lower(),board_player) )
submit.grid(row=0, column=5, columnspan=5, padx=5, pady=1)

for r in range(10):
    lbl = Label(root, text=to_letter[r].upper(), font=("Arial", 12), bg="#00BFFF")
    lbl.grid(row=r+1, column=25, padx=5)

for c in range(10):
    lbl = Label(root, text=str(c+1), font=("Arial", 12), bg="#00BFFF")
    lbl.grid(row=0, column=c+26)

for r in range(10):
    for c in range(10):
        lbl=Label(root, width=4, height=2, bg="blue", relief="solid", borderwidth=1)
        lbl.grid(row=r+1, column=c+26, padx=1, pady=1)
        labels2[r][c]=lbl
        

new_game_btn = Button(root, text="New Game", command=lambda:new_game())
new_game_btn.grid(row=12, column=0, columnspan=5)

root.mainloop() 