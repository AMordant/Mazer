# Mazer
A python maze generator with tkinter real time graphic rendering using a coloration based method to assure solution.

![Demonstration of the algorithm](assets/demo.gif)

## Table of contents

1. [Dependencies](#packs)
2. [Utilisation](#use)
3. [Core work](#core-work)
    1. [Coloration system](#colors)
    2. [Remove_cyclecoords](#rm_cycle)
    3. [Mainloops](#main)


## Dependencies <a name="packs"></a>
For this program to run, you only need python and tkinter installed.\
(Tkinter should be included in the python base package)
* [Python 3.x](https://www.python.org/)
* [tkinter](https://docs.python.org/3/library/tkinter.html)

## Use <a name="use"> </a>
Once the files are downloaded, you can alter the two top variables "size" and "DimC" to change respectively the size of the maze (i.e. number of cells, keep in mind the number will be multiplied by two to account for the walls which are the same size as the cells) and the display size of each cell.\
Then, you execute the program as you normally would with any other programs. The display will render and launch the generation automatically one time. You can then redo the generation process as many times as you wish by clicking the restart button. 

## Core work <a name="core-work"> </a>

**This is a modular program, using a function-based code to ease the addition of new features and understanding of the code.**

The base concept of this program rely on a random selection of cells that then randomly select a neighbour until they are all connected. 

+ Coloration system <a name="colors"> </a>\
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;To ensure both aesthetics and connection of all cells, the use of coloration is ideal. The idea is to repeat the main steps until all cells share the same color, meaning they are all connected.\
To achieve this, 3 functions are used:

  + `single_colors(existing=List)`-> Generates a random color not included in the existing list, used only at the start to give a distinct color to each cell.
  + `change_color(old,new)` -> Replaces the color of each 'old' colored cells to the 'new' one, ensuring that all connected cells share the same color.e
  + `maze_step(start,target,wall)`-> Sets the color of `target` and `wall` to the `start` one, then calls change_color to update the `target` cluster if it exists. Maze_step is the control master of all coloration in this program. It is the one called during each iteration.
+ `remove_cyclecoords(subset)` <a name="rm_cycle"> </a> -> Removes for each cell in the subset all directions from the possible choices pointing to a same-colored cell. 

+ Mainloops <a name="main"> </a>\
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;For each iteration, the program calls either one of the 2 following function, based on if it is on the first or second phase.

  + `link_all_cells()` -> Uses the `autonomous` dictionnary to make sure it linked at least with one other cell each one. This function calls maze_step to colorate and loops on itself via tkinter's root.after, allowing the real time display.
  + `link_groups()` -> Uses the `grouped_colors` dictionnary to loop through by choosing first a random color then a random cell with this color to apply the maze_step before looping on itself again via the tkinter's root.after.

+ Other functions:
  + `mainloop` -> Launches both `link_all_cells` and once finished, `link_groups`.
  + `start` -> Main of the program, outside of the tkinter initialisation it calls everything.
  + `quit` -> quits the interface.
