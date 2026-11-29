package main

func quickSortIterative(arr []int) {
	n := len(arr)
	if n <= 1 {
		return
	}

	stack := make([]int, 0, n)
	stack = append(stack, 0, n-1)

	for len(stack) > 0 {
		high := stack[len(stack)-1]
		stack = stack[:len(stack)-1]

		low := stack[len(stack)-1]
		stack = stack[:len(stack)-1]

		pivotIndex := partition(arr, low, high)

		if pivotIndex-1 > low {
			stack = append(stack, low, pivotIndex-1)
		}

		if pivotIndex+1 < high {
			stack = append(stack, pivotIndex+1, high)
		}
	}
}