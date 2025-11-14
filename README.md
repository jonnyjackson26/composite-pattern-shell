Jonny Jackson 10931778
Program 6 - Composite Pattern CS 3450 UVU

# example run:

```
top> list
file1 middle file7 another
top> listall
top:
   file1
   middle:
      file2
      file3
      bottom:
         file4
         file5
      file6
   file7
   another:
      file8
top> chdir middle
middle> count
3
middle> countall
5
middle> up
top> q
```

# instructions:

```
Write a program that simulates the directory listing commands of popular operating command shells. You will support the following commands:

list
lists the entries in the current directory horizontally
listall
prints a hierarchical listing of the current directory subtree (starting from the current node)
chdir <entry>
changes directory to the named, adjacent subdirectory
up
moves up the tree to the parent (like cd ..)
count
prints the number of files (not directories) in the current directory
countall
prints the number of files (not directories) in the subtree starting from the current node
q
quit the program
You will begin by reading in a file that contains a directory tree. Here is a sample:

top:
   file1
   middle:
      file2
      file3
      bottom:
         file4
         file5
      file6
   file7
   another:
      file8
Directories end with a colon. Print a prompt with the current directory name. Here is a sample session using the sample tree:

top> listall
top:
   file1
   middle:
      file2
      file3
      bottom:
         file4
         file5
      file6
   file7
   another:
      file8
top> count
2
top> countall
8
top> chdir file1
no such directory
top> chdir middle
middle> list
file2 file3 bottom file6
middle> listall
middle:
   file2
   file3
   bottom:
      file4
      file5
   file6
middle> count
3
middle> up
top> list
file1 middle file7 another
top> chdir another
another> list
file8
another> up
top> chdir middle
middle> chdir bottom
bottom> list
file4 file5
bottom> ip
invalid command
bottom> up
middle> up
top> q
Needless to say, you’ll be reading into a composite structure.

Here’s a sample main program (you don’t have to have an Explorer class):

import java.io.*;
import java.util.Scanner;
public class Main {
    public static void main(String[] args) {
        try {
            FileInputStream fileInput = new FileInputStream("directory.txt");
            Directory root = DirectoryFactory.createDirTree(fileInput);
            Explorer exp = new Explorer(root);
            Scanner inputScanner = new Scanner(System.in);
            PrintStream output = System.out;
            exp.process(inputScanner, output);
            fileInput.close();
            inputScanner.close();
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
Explorer is a wrapper for the composite, interprets user commands, and calls the right component methods while keeping track of the current directory. Enjoy!

Design Notes:

This is an exercise in using the Composite pattern and internal iteration. A good way to lose at least 15 points is to write or use a method that identifies the subtype of an object, such as isLeaf().
Do NOT use external iteration. (Don’t write an Iterator.) Unless you want to make it much harder than it has to be…
In the input file, subdirectories are indicated by series of three spaces.
Listall: when you are in a subdirectory, and you do a listall, start the current level at the left side.
Note that the data file I will use to test your program is more complicated than the sample given. Be sure to test your program thoroughly!!!
```
