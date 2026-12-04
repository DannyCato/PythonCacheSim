import dataStructures
import math
import random
import argparse

from cache import Cache, LRUCache, RandomCache

ADDRESS_SIZE_BITS = 32

def terminal_input(cache: Cache):
    """
        Intake values for the cache from the terminal
    """
    while True:
        print("Provide a word address")
        raw_address = input()

        if not raw_address.isdecimal():
            raw_address = raw_address.lower()
            match raw_address: 
                case "help" | "h":
                    print("Valid Commands:\n[help | h] [clear | c]\n[history | h] [print | p]")
                case "clear" | "c":
                    cache.reset()  
                    print("cache cleared")
                case "history" | "h":
                    print(cache.history)
                case "print" | "p":
                    cache.showCache()
                case _:
                    print("Error: Unknown Command")
            continue
        else:
            cache.push(int(raw_address))

def arrayNums(maximumValue: int, maximumIndicies: int):
    """
    create a random array of numbers ranging from 0 to maximum value of size maximum indicies
    """
    entries = list()
    # for _ in range(blocks * (BlocksPerSet * 2)):
    for _ in range(maximumIndicies):
        entry = random.randint(0, maximumValue)
        entries.append(entry)
    return entries

def pushArray(cache: Cache, entries: list[int]):
    """
    pushes an array of values into the cache
    """
    hits = 0
    for i in entries:
        if cache.push(i):
            hits += 1
    return hits

def sim_input(cache: Cache, entries: list[int]):
    """
    Simulate the input from a list of ints and print out the history, hits, and hit rate
    """
    hits = pushArray(cache, entries)
    if cache.history._length < 10000:
        print(cache.history)
    print(f"{hits} hits in {len(entries)} mem calls")
    print(f"hit rate of {round(hits/len(entries) * 100, 3)}%")
    exit(0)

def main():
    parser = argparse.ArgumentParser("Group 4 Caching Scheme")
    parser.add_argument("-t", "--test", action="store_true", help="Run in testing mode")
    parser.add_argument("--less", action="store_false", help="Does not print to the screen when it does not need to", default=True)
    parser.add_argument("--warm", action="store_true", help="Preload the cache with some values before using it ", default=False)
    # parser.add_argument("-s", "--sets", type=int, choices=[int(2**i) for i in range(11)], required=False, help="Predetermine the set size instead of being asked", default=0)
    # parser.add_argument("-b", "--blocks", type=int, choices=[int(2**i) for i in range(15)], required=False, help="Predetermine the block size in words instead of being asked", default=0)
    # parser.add_argument("-bs", "--blocks-per-set", type=int, choices=[int(2**i) for i in range(4)], required=False, help="Predetermine the number of blocks per set instead of being asked", default=0)
    # parser.add_argument("-w", "--words-per-block", type=int, choices=[int(2**i) for i in range(3)], required=False, help="Predetermine the block size instead of being asked", default=0)
    update_policy = parser.add_mutually_exclusive_group()
    update_policy.add_argument("-l", "--LRU", action="store_true", help="Use an LRU update scheme", default=False)
    update_policy.add_argument("-r", "--Rand", action="store_true", help="Use a random update scheme", default=False)
    # update_policy.add_argument("-f", "--FIFO", action="store_True", help="Use a FIFO update scheme")

    arguments = vars(parser.parse_args())
    inSimMode = arguments["test"]

    # Begin Getting input for the Cache Sizing
    print("The power of two for the nominal size of the cache in bytes: 2^", end="")
    nominal_cache_size = 2**int(input())
    print("Nominal Size is", nominal_cache_size, "bytes")  

    print("The Number of words per block: ", end="")
    wordsPerBlock = int(input())
    print("Number of words per block is", wordsPerBlock)  
    bytesPerBlock = wordsPerBlock * 4
    print("Number of bytes per block is", bytesPerBlock)  

    blocks = (nominal_cache_size) // bytesPerBlock 
    print("Number of blocks is", blocks)

    while True:
        print("Mapping Style? DM/S") #Direct Mapped or Set Associative
        style = input().upper()

        if (style == "S"):
            print("Number of blocks per set: ", end="") #N way set associative 
            BlocksPerSet = int(input())
            if BlocksPerSet == 1:
                print("1 block per set is direct mapped, try again")
                continue
        elif (style == "DM"):
            BlocksPerSet = 1
        else:
            print(f"Error: Bad input, please input 'S' or 'DM'") 
            continue
        break
    
    sets = math.ceil(blocks / BlocksPerSet)
    print("Number of", "Sets" if BlocksPerSet != 1 else "Blocks","is", sets)        


    # create the cache with its specific update policy
    queueBits = 0
    if (arguments["LRU"]):
        print("LRU Updates")
        cache = LRUCache(blocks, BlocksPerSet, wordsPerBlock, arguments["less"])
        queueBits = int(math.log2(BlocksPerSet))
    else:
        print("Random Updates")
        cache = RandomCache(blocks, BlocksPerSet, wordsPerBlock, arguments["less"])

    # Calculate the real size of the valeus given
    addrBitsPerBlock = int(math.log2(wordsPerBlock) + 2)
    addrBitsPerSet = int(math.log2(sets))
    tagSize = ADDRESS_SIZE_BITS - (addrBitsPerSet + addrBitsPerBlock)
    statusBits = 1 + tagSize + queueBits
    realCacheSize = nominal_cache_size + blocks * (statusBits) / 8
    print(f"Cache would take {realCacheSize}B.\nTotal Status bits is {statusBits} \ntag of {tagSize}b, w/ {addrBitsPerBlock} bits per block and {addrBitsPerSet} bits per set")
    print(f"{queueBits} bits to hold an LRU Queue") if queueBits > 0 else None

    # if the cache should be warmed or in Sim mode, determine a suitable maximum value
    if arguments["warm"] or inSimMode:
        maximumValue = 2**random.randint(5,tagSize) - 1
        print(f"Maximum Value for Sim and Warming is {maximumValue}")

    # Populate Cache
    if arguments["warm"]:
        print("Warming")
        entries = arrayNums(maximumValue, blocks * 2)
        pushArray(cache, entries)
        print("Warmed")

    # Do Cache
    print("Running")
    if inSimMode:
        maximumIterations = blocks * sets * random.randint(1, 30)
        print(f"Sim Mode Maximum Iterations {maximumIterations}")
        entries = arrayNums(2**random.randint(5,tagSize + 1) - 1, maximumIterations)
        sim_input(cache, entries)
    else:
        terminal_input(cache)
        
            

if __name__ == "__main__":
    main()