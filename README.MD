# Python Cache Simulator

This is a short project that contains implements a hardware cache similar to the ones found in a CPU

These can either be made as `Direct-Mapped` or `Set-Associative`, with a lot of freedom about how they can truly be arranged

Additionally, these can be configured to run with different replacement policies:

- Random Replacement
- Least Recently Used (`LRU`)

## Running the Code

Most basically, it can be used with this terminal command:

``` Bash
python main.py
```

To adjust the control flow of the program, many command line arguments are implemented. These can be used interchangably implemented with one per section.

### Changing Cache Replacement Polices

Which will start an interactive session where the user can directly put the addresses they want to access in.

Alternatively you can specify what kind of Cache Replacement Policy you want to use with these commands:

``` Bash
python main.py --Rand
```
For `RandomCache`


or

``` Bash
python main.py --LRU
```
For `LRUCache`

By default, the Random Replacement Policy is used.

### Running Simulation Mode

To run in simulation mode, use the following command:

```
python main.py --test 
```

This will create a random set of tests in a random range to fill the cache with.

When not in this mode, the user will be prompted to fill in the addresses to send to the cache.

### Running Quiet Mode

To run the simulation quietly, use the following command:

```
python main.py --less
```

### Warming the Cache

You may want to prefill the cache with values before the user or simulation can interact with it, as if it has been running for a while without affecting statistics. Use the following command:

```
python main.py --warm
```

## Intracting with the Program

### Pushing Addresses

The user will be prompted to give addresses when running the program in the default terminal mode. The input expects a string sequence of decimal numbers that it can translate into an integer value

Outside of a few special commands, if it is unable to cast to an integer then it will fail and prompt for a new value.

### Terminal Commands

Some additional commands can be run while the program is running in the default terminal mode. These are meant to provide additional insight into the system. In no order, these are:

- `help`, which prints a list of all the implemented commands
- `clear` or `c`, which clears the cache
- `history` or `h`, which prints a list of all the pushes to the cache and their corresponding results
- `print` or `p`, which prints a rough view of the cache

Everything else attempted to be inserted that is not just numbers will be treated as invalid command and fail.

## Implementation Details

### Cache is Always `Set-Associative`*

The `Cache` is always developed as if it were `Set-Associative`. This is done to optimize the amount of code written overall, and not need another specific implementation for if it is `Direct-Mapped`. 

This is possible because when using a `Direct-Mapped` cache, it is functionally the same as saying a `Set-Associative` cache with sets of one block each. 

### Block Address are Stored in Cache

The internal `Cache` does not store the real word address that is given to it. Instead, it saves the "Block Address" of it. This is done to ensure that the system can scale to meet blocks of any size and still be able to take the overall address. This will mean, that sometimes when switching a cache line in a miss, it will print a wrong address, that is technically correct to the terminal. 

There are ways of getting around this issue, but it is a problem with an unintentional side effect of making this more accurate to how real caches work. For that, it is worth keeping it in

### Object-Oriented-ness of the  Cache

All the Cache implementations are written as concrete realizations of the greater `Cache` Abstract Class. It provides some basic common methods that all caches need need in order to work.

For all caches, if the given address hits to a block or set within itself, then it should return. Otherwise, it should use its implementation specific update policy to set a new value in the cache. The `Cache` class contains all the steps to determine a hit. This means that all its children only need to add a definition for a replacement policy to be functional.

For `RandomCache`, this policy is incredibly basic. If the address does not hit, then it just picks a random number within the range of the addresses cache line and updates that one. 

For `LRUCache`, there are more moving parts, but the overall idea remains the same. Whenever a new value is set, the value is enqueued into a `Queue`-type of structure. This is a First-In, First-Out data structure meaning that when its empty, meaning that the oldest item (first when starting from empty) enqueued into the Queue will be the one dequeued first. Using this, combined with a "plucking" algorithm that simply removes a value from the list and then enqueues creates a Least Recently Used or `LRU` Queue. Putting these values in the right place. 

### LRU Queue Implementation Specifics

The code actually uses a specific implementation called the `CircularQueue`, which is designed to use within a fixed array size and simply write over itself. This requires a little more overhead with head and tail indexing, as well as dealing with out of bounds indexing. This was used because it provided O(n) access time complexity and O(c) memory complexity meaning it could be scaled to monstrous sizes.