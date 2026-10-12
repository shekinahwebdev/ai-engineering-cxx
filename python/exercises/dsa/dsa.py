def listCreation(l1,l2):
    odd_index_list = []
    even_index_list = []


    for x in l1:
        if l1.index(x) % 2 != 0:
            odd_index_list.append(x)
    print("Element at odd-index positions from list one")
    print(odd_index_list)

    for y in l2:
        if l2.index(y) % 2 == 0:
            even_index_list.append(y)
    print("Element at even-index positions from list two")
    print(even_index_list)


    print("Printing Final third list")
    l3 = odd_index_list + even_index_list
    print(l3)
    


l1 = [3, 6, 9, 12, 15, 18, 21]
l2 = [4, 8, 12, 16, 20, 24, 28]
listCreation(l1,l2)




list1 = [34, 54, 67, 89, 11, 43, 94]
list1.pop(4)
print(f"List After removing element at index 4 {list1}")

list1.insert(2,11)
print(f"List after Adding element at index 2 : {list1}")

list1.append(11)
print(f"List after Adding element at last {list1}")


sample_list = [11, 45, 8, 23, 14, 12, 78, 45, 89]
first_chunk = sample_list[0:3]
print(f"Chunk 1 {first_chunk}")
first_chunk.reverse()
print(f"After reversing it {first_chunk}")

second_chunk = sample_list[3:6]
print(f"Chunk 2 {second_chunk}")
second_chunk.reverse()
print(f"After reversing it {second_chunk}")

third_chunk = sample_list[6:9]
print(f"Chunk 3 {third_chunk}")
third_chunk.reverse()
print(f"After reversing it {third_chunk}")

