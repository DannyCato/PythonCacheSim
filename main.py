import dataStructures
import math
import random
import argparse

from cache import Cache, LRUCache, RandomCache

def _short(arg: str):
    return "-" + arg 

def _long(arg: str):
    return "--" + arg 

def index_of(l, value):
    index = 0
    for i in l:
        if i == value:
            return index
        index += 1
    return None

def main():
    parser = argparse.ArgumentParser("Group 4 Caching Scheme")
    parser.add_argument("-s", "--sim", action="store_true", help="Run in Sim mode")
    update_policy = parser.add_mutually_exclusive_group()
    update_policy.add_argument("-l", "--LRU", action="store_true", help="Use an LRU scheme")
    update_policy.add_argument("-r", "--Rand", action="store_true", help="Use a random update scheme")

    arguments = vars(parser.parse_args())
    inSimMode = arguments["sim"]

    print("The power of two for the nominal size of the cache in bytes: 2^", end="")
    nominal_cache_size = 2**int(input())
    print("Nominal Size is", nominal_cache_size, "bytes")  
    print("The Number of words per block: ", end="")
    wordsPerBlock = int(input())
    bytesPerBlock = wordsPerBlock * 4
    print("Number of words per block is", wordsPerBlock)  
    print("Number of bytes per block is", bytesPerBlock)  

    blocks = (nominal_cache_size) // bytesPerBlock 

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

    if inSimMode:
        entries = list()
        for i in range(blocks):
            entry = random.randint(0, 5*blocks)
            entries.append(entry)

    # if (arguments["LRU"]):
    #     cache = LRUCache(blocks, BlocksPerSet, wordsPerBlock)
    # else:
    #     cache = RandomCache(blocks, BlocksPerSet, wordsPerBlock)
    cache = LRUCache(blocks, BlocksPerSet, wordsPerBlock)

    while True:
        print("Provide a word address")
        raw_address = input()

        if not raw_address.isdecimal():
            match raw_address: 
                case "clear" | "c":
                    cache.reset()  
                    print("cache cleared")
                case "history" | "h":
                    print(cache.history)
                case _:
                    print("Error: Unknown Command")
            continue
        else:
            cache.push(int(raw_address))
            

if __name__ == "__main__":
    main()