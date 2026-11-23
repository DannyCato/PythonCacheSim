import dataStructures
import math
import random
import argparse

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

    # + 1 for whole number output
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
    # end while
    
    sets = math.ceil(blocks / BlocksPerSet)
    print("Number of", "Sets" if BlocksPerSet != 1 else "Blocks","is", sets)

    if inSimMode:
        entries = list()
        for i in range(blocks):
            entry = random.randint(0, 5*blocks)
            entries.append(entry)
        #end for
    # else:
    #     print(f"Staying in manual mode...")
    

    # if BlocksPerSet == 1:
    #     offset = math.log2(bytesPerBlock)
    #     idx = math.log2(blocks)
    #     tag = 32 - (offset + idx)
    #     SizeOfCache = nominal_cache_size + blocks * ((1 + tag) / 8)
    #     print(f"Blocks in cache: {blocks}\nNumber of sets: {sets}\nPartition: offset- {offset} index - {idx} offset - {tag}\nReal size: {SizeOfCache}")
    # else:
    #     offset = math.log2(bytesPerBlock)
    #     idx = math.log2(sets)
    #     tag = 32 - (offset + idx)
    #     SizeOfCache = nominal_cache_size + blocks * (((1 + int(math.ceil(math.log2(BlocksPerSet)))) + tag) // 8)
    #     print(f"Blocks in cache: {blocks}\nNumber of sets: {sets}\nPartition: offset- {offset} index - {idx} offset - {tag}\nReal size: {SizeOfCache}")

    # LRU_Finder = dataStructures.CircularQueue(sets)
    # if BlocksPerSet == 1:
    #     cache = [-1 for _ in range(sets)]
    # else:
    cache = [[-1 for _ in range(BlocksPerSet)] for _ in range(sets)]
    history = list()
    LRUs = [dataStructures.CircularQueue(blocks) for _ in range(sets)]

    while True:
        print("Provide a word address")
        raw_address = input()
        address = 0

        if not raw_address.isdecimal():
            match raw_address: 
                case "clear" | "c":
                    cache.clear()  
                    print("cache cleared")
                case "history" | "h":
                    for i in history:
                        print(i)
                case _:
                    print("Error: Unknown Command")
            continue
        else:
            raw_address = int(raw_address)
            address = int(raw_address) // wordsPerBlock

        index = int(address % sets)
        # print("index is",index)
        list_at_index = cache[index]
        real_ind = index_of(list_at_index, address)
        if address in list_at_index:
            print(f"Hit for {raw_address} located at", "" if BlocksPerSet == 1 else f"Set {index} in", f"block {index if BlocksPerSet == 1 else real_ind}")
            history.append(f"Hit:True,\tRawAddr:{raw_address},\tRealAddr:{address},\tSetIndex:{index},\tBlockIndex:{real_ind},\tReplaced:N/A")
            # LRU_Finder
        else:
            random_index = 0
            if -1 in list_at_index:
                for i in list_at_index:
                    if i == -1:
                        break
                    random_index += 1
            else:
                random_index = random.randint(0,len(list_at_index)-1)
            old_val = list_at_index[random_index]
            print(old_val)
            print(f"Miss! :(\nPutting {raw_address}", "" if BlocksPerSet == 1 else f"Set {index} in", f"at block {index if BlocksPerSet == 1 else random_index}. Replacing {(old_val if old_val != -1 else 'Invalid')}")
            list_at_index[random_index] = address
            history.append(f"Hit:False,\tRawAddr:{raw_address},\tRealAddr:{address},\tSetIndex:{index},\tBlockIndex:{random_index},\tReplaced:{(old_val if old_val != -1 else 'Invalid')}")
            # LRU_Finder.dequeue()
            # LRU_Finder.enqueue(address)    main()
            

if __name__ == "__main__":
    main()