import tkinter as tk
from random import randint, choice

size = 30 #User can define the number of cells here, can be subsituted for an input function call.
dimC = 15 #Number of pixels for each cells, can later implement a calculation based on user's screensize using tkinter winfo_screen functions. 

#Graphic rendering initialisation.
root = tk.Tk()
root.title("Maze Generator")
root.config(bg='black')
canvas = tk.Canvas(root, width=(size*2+1) * dimC, height=(size*2+1) * dimC, background="black", highlightthickness=0)

#Quit button function.
def quit():
    root.destroy()

#Main function, calls every other function needed to generate and display the maze (called by restart button and at the end of the program once to start it).
def start():
    # Grid creation, the grid is the size of each cells times (the number of cells * 2). We duplicate each cell to create "wall cells" around each colored cell. 
    grid = {0: [-1] * (size*2+1)} #Initialize all to be wall cells
    for i in range(size): # select those who'll be colored cells (one in two)
        grid[2*i+1] = [-1,0]*size + [-1]
        grid[2*i+2] = [-1] * (size*2+1)
    grid[size*2] = [-1] * (size*2+1)

    def single_colors(existing): #gives a color never given before.
        couleur = "#{:06x}".format(randint(0, 0xFFFFFF))
        while couleur in existing:
            couleur = "#{:06x}".format(randint(0, 0xFFFFFF))
        existing.add(couleur)
        return couleur

    #Defining all used data structures storing valuable information.
    couleurs = set()
    grouped_colors = {}
    cell_color = {}
    grid_Ids = {}

    for row, values in grid.items(): #Rendering of the cells while storing Ids. 
        for col, value in enumerate(values):
            x1, y1 = col * dimC, row * dimC
            x2, y2 = x1 + dimC, y1 + dimC
            if value == -1:
                grid_Ids[(row, col)] = canvas.create_rectangle(x1, y1, x2, y2, fill='black', outline='')
            else:
                couleur = single_colors(couleurs)
                cell_color[(row, col)] = couleur
                grouped_colors[couleur] = {(row, col)}
                grid_Ids[(row, col)] = canvas.create_rectangle(x1, y1, x2, y2, fill=couleur, outline='')


    # --- Possible pathways generation ---
    total_size = size*2
    cards_dict = {(1,1):['S','E'],
                  (1,total_size-1): ['S','W'],
                  (total_size-1,1): ['N','E'],
                  (total_size-1,total_size-1):['N','W']}

    #Setting the directions from the actual cell where the next cell isn't either a border or the same color already
    for row, values in grid.items():
        for col in range(len(values)):
            if row % 2 == 1 and col % 2 == 1:
                if not (row, col) in cards_dict:
                    if row == 1:
                        cards_dict[(row, col)] = ['S','E','W']
                    elif col == 1:
                        cards_dict[(row, col)] = ['N','S','E']
                    elif row == total_size-1:
                        cards_dict[(row, col)] = ['N','E','W']
                    elif col == total_size-1:
                        cards_dict[(row, col)] = ['N','S','W']
                    else:
                        cards_dict[(row, col)] = ['N','S','E','W']

    #Movement dictionnaries, allowing easy manipulation and achieving better readability in the code below.
    movement = { #Movement gives the coords of the cell in that direction when added to the current cell coords.
        'N' : (-2,0),
        'S' : (2,0),
        'E' : (0,2),
        'W' : (0,-2)
    }
    opposite_movement = {
        'N': 'S',
        'S': 'N',
        'E': 'W',
        'W': 'E'
    }

    #Function that changes all cells from a certain color to another. (Used whenever a cell gets overiden by another during the coloration process)
    def change_color(old_color, new_color):
        if old_color == new_color:
            return
        # update cell_color and canvas
        for coord, color in list(cell_color.items()):
            if color == old_color:
                cell_color[coord] = new_color
                canvas.itemconfig(grid_Ids[coord], fill=new_color)
        # merge grouped_colors sets if old_color exists
        if old_color in grouped_colors:
            # ensure new_color key exists
            grouped_colors.setdefault(new_color, set()).update(grouped_colors[old_color])
            del grouped_colors[old_color]

    #Removes directions from the cells that points to a same colored one.
    def remove_cyclecoords(subset):
        for cells in list(subset):
            if cells in cards_dict.keys():
                # iterate a copy of the list because we may modify cards_dict[cells]
                for direction in list(cards_dict[cells]):
                    dx, dy = movement[direction]
                    nx, ny = cells[0] + dx, cells[1] + dy
                    if (nx, ny) in subset:
                        if len(cards_dict[cells]) <= 1:
                            del(cards_dict[cells])
                        else:
                            cards_dict[cells].remove(direction)

    autonomous = list(cell_color.keys())

    #Manage the color changes whenever a cell is connected to another one (calls change colors on the old_cell group, and changes the color of the wall cell)
    def maze_step(startc, targetc, wallc):
        cx, cy = startc
        nx, ny = targetc
        wx, wy = wallc
        color = cell_color[(cx, cy)]
        old_color = cell_color[(nx, ny)]
        # set wall color
        cell_color[(wx, wy)] = color
        canvas.itemconfig(grid_Ids[(wx, wy)], fill=color)
        if color not in grouped_colors:
            grouped_colors[color] = {(cx, cy)}
        change_color(old_color, color)


    def mainloop():
        def link_all_cells():
            #While still existing not linked cells (== not the same color everywhere), chooses among those and links them.
            if len(autonomous) != 0:
                cx, cy = choice(autonomous)
                autonomous.remove((cx, cy))
                direction = choice(cards_dict[(cx, cy)]) 
                dx, dy = movement[direction]
                # remove that direction from cx,cy
                cards_dict[(cx, cy)].remove(direction)
                nx, ny = cx + dx, cy + dy
                if (nx, ny) in autonomous:
                    autonomous.remove((nx, ny))
                wx, wy = cx + dx//2, cy + dy//2

                # remove opposite from neighbor
                if (nx, ny) in cards_dict:
                    if opposite_movement[direction] in cards_dict[(nx, ny)]:
                        cards_dict[(nx, ny)].remove(opposite_movement[direction])
                maze_step((cx, cy), (nx, ny), (wx, wy))
                root.after(3, link_all_cells)
            else:
                #Links all groups of cells together until only one color remains.
                def link_groups():
                    if len(grouped_colors) != 1:
                        subset = choice(list(grouped_colors.keys()))
                        remove_cyclecoords(set(grouped_colors[subset]))
                        direction = None
                        while not direction:
                            if len(grouped_colors.get(subset, [])) != 0:
                                cell = choice(list(grouped_colors[subset]))
                                # ensure cell is a valid card cell
                                tries = 0
                                while cell not in cards_dict.keys() and tries < 50:
                                    cell = choice(list(grouped_colors[subset]))
                                    tries += 1
                                if cell not in cards_dict.keys():
                                    # can't find a valid cell in this subset, remove it and continue
                                    try:
                                        grouped_colors[subset].remove(cell)
                                    except KeyError:
                                        pass
                                elif cards_dict[cell] == []:
                                    grouped_colors[subset].remove(cell)
                                else:
                                    direction = choice(cards_dict[cell])
                                    cards_dict[cell].remove(direction)
                                    cx, cy = cell
                                    dx, dy = movement[direction]
                                    nx, ny = cx + dx, cy + dy
                                    wx, wy = cx + dx//2, cy + dy//2
                                    if (nx, ny) in cards_dict.keys() and opposite_movement[direction] in cards_dict[(nx, ny)]:
                                        cards_dict[(nx, ny)].remove(opposite_movement[direction])
                                    maze_step((cx, cy), (nx, ny), (wx, wy))
                                    root.after(5, link_groups)
                            else:
                                # no more cells in this subset -> delete group and try again
                                if subset in grouped_colors:
                                    del grouped_colors[subset]
                                link_groups()
                    else:
                        color = next(iter(grouped_colors))
                        canvas.itemconfig(grid_Ids[(1,0)], fill=color)
                        canvas.itemconfig(grid_Ids[(size*2-1,size*2)], fill=color)

                link_groups()
        link_all_cells()
    mainloop()


Starting = tk.Button(root, text='Restart', font=('Arial', 14), bg='antiquewhite', command=start)
Starting.grid(column=0, row=0, padx=10, pady=10)
tk.Button(root, text='Exit', font=('Arial', 14), bg='antiquewhite', command=quit).grid(column=2, row=0, padx=10, pady=10)
canvas.grid(column=1, row=1)

start()

Starting.config(state='active')
root.mainloop()
