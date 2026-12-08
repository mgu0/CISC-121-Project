# Image Sorting and Searching Visualiser

**Demo video:**

[![Demo video](https://img.youtube.com/vi/z7Tf4XoyMYY/0.jpg)](https://www.youtube.com/watch?v=z7Tf4XoyMYY)

CISC 121 Project by Michael Gu

## Project Description

This project cuts a picture into thin strips and scrambles them. You can then pick a sorting algorithm and watch it put the picture back together one step at a time. Then, you can watch the picture slowly come back together as the algorithm runs.

The Searching tab works on the same picture. You click a strip and watch linear, binary or interpolation search look for it.

## Features

**Sorting tab**
- Bubble, insertion, selection, merge and quick sort
- Starting order can be random, reversed or nearly sorted
- Yellow box shows the two strips being compared and red shows a swap or write
- Counts comparisons and swaps/writes so you can compare the algorithms

**Searching tab**
- Linear, binary and interpolation search
- Click any strip to make it the target
- Binary and interpolation search show the strips in sorted order since they only work on sorted data
- In binary search strips that have ruled out get darkened so you can see the search range shrink

**Controls**
- Play, Pause and Step through one step at a time
- Shuffle for a new starting order
- Slider for the number of strips
- Slider for the speed
- Upload your own picture

## Installation

You need Python 3 (I used Python 3.13)

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Install Pillow:

```
pip install pillow
```

## How to run

From the project folder run:

```
python main.py
```

Run it from inside the project folder (I'm using PyCharm and it does this by default) or it won't find `default.jpg` and the theme.

**Using It**
1. In the Sorting tab pick an algorithm and a starting order, then press Play.
2. Use the Speed slider to speed it up or Step to go one step at a time.
3. Switch to the Searching tab, click any strip, then press Play (This usually goes very fast so either max out slices and turn speed all the way down or step through manually).
4. Try the same strip with linear, binary and interpolation search and compare.

## Lessons learned

- How the different sorts actually behave and not just their code. Insertion sort is very fast on a nearly sorted picture, selection sort always does the same number of comparisons no matter the starting order, and quick sort is slow on a reversed picture/nearly sorted picture.
- Binary search only works on sorted data. Running it on the scrambled picture before I forced binary search to only work on sorted pictures made it miss most of the strips.
- Interpolation search finds the strip on the first try here because the strip numbers are evenly spread out, which is exactly the case it is designed for.
- Merge sort and insertion sort copy values instead of swapping them, so I had to handle "writes" as well as swaps in the animation.
- Themes like Breeze only change the ttk widgets, so I had to switch my sliders from `tk.Scale` to `ttk.Scale` for them to match.

## Opportunities

- Heap sort and other algorithms
- Sorting strips by colour or brightness instead of position
- Sound effects for compares and swaps

## Wins

- Turning a picture into the thing being sorted, so you can see each algorithm's pattern in the picture itself
- Learning all about Tkinter, Pillow, and custom Tkinter themes
- The bubble, insertion, selection, linear, binary and interpolation code
- Uploading custom pictures

## Extra

- Breeze ttk theme Github: https://github.com/MaxPerl/ttk-Breeze
