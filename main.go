package main

import (
	"encoding/csv"
	"fmt"
	"math/rand"
	"os"
	"strconv"
	"time"
)

type ExperimentConfig struct {
	Sizes       []int
	Scenarios   []string
	WarmupRuns  int
	MeasureRuns int
	OutputFile  string
}

func main() {
	config := ExperimentConfig{
		Sizes:       []int{1000, 5000, 10000, 25000, 50000},
		Scenarios:   []string{"Aleatorio", "Ordenado", "Inverso"},
		WarmupRuns:  30,
		MeasureRuns: 30,
		OutputFile:  "resultados_ordenacao.csv",
	}

	rand.Seed(time.Now().UnixNano())

	file, err := os.Create(config.OutputFile)
	if err != nil {
		fmt.Printf("Erro ao criar arquivo CSV: %v\n", err)
		return
	}
	defer file.Close()

	writer := csv.NewWriter(file)
	defer writer.Flush()

	header := []string{"Algoritmo", "Tamanho_N", "Cenario_Vetor", "Rodada", "Tempo_Microsegundos"}
	if err := writer.Write(header); err != nil {
		fmt.Printf("Erro ao escrever cabeçalho no CSV: %v\n", err)
		return
	}

	fmt.Println("==========================================================")
	fmt.Println("  INICIANDO COLETA AUTOMATIZADA DE DADOS (GOLANG)         ")
	fmt.Println("==========================================================")

	algorithms := []struct {
		Name string
		Sort func([]int)
	}{
		{"MergeSort", mergeSort},
		{"QuickSort_Iterativo", quickSortIterative},
		{"QuickSort_Recursivo", func(arr []int) {
			if len(arr) > 0 {
				quickSort(arr, 0, len(arr)-1)
			}
		}},
	}

	totalExperiments := len(config.Sizes) * len(config.Scenarios) * len(algorithms)
	currentExp := 0

	for _, n := range config.Sizes {
		for _, scenario := range config.Scenarios {
			baseArray := generateArray(n, scenario)

			for _, algo := range algorithms {
				currentExp++
				fmt.Printf("[%d/%d] Medindo N=%d | Cenário=%s | Algoritmo=%s...\n",
					currentExp, totalExperiments, n, scenario, algo.Name)

				for w := 0; w < config.WarmupRuns; w++ {
					workArray := cloneArray(baseArray)
					algo.Sort(workArray)
				}

				for r := 1; r <= config.MeasureRuns; r++ {
					workArray := cloneArray(baseArray)

					start := time.Now()
					algo.Sort(workArray)
					duration := time.Since(start)

					durationMicros := float64(duration.Nanoseconds()) / 1000.0

					record := []string{
						algo.Name,
						strconv.Itoa(n),
						scenario,
						strconv.Itoa(r),
						fmt.Sprintf("%.4f", durationMicros),
					}
					if err := writer.Write(record); err != nil {
						fmt.Printf("Erro ao escrever linha no CSV: %v\n", err)
					}
				}
				writer.Flush()
			}
		}
	}

	fmt.Println("==========================================================")
	fmt.Printf("  COLETA FINALIZADA! Arquivo gerado: '%s'\n", config.OutputFile)
	fmt.Println("==========================================================")
}

func generateArray(size int, scenario string) []int {
	arr := make([]int, size)
	switch scenario {
	case "Aleatorio":
		for i := 0; i < size; i++ {
			arr[i] = rand.Intn(size * 10)
		}
	case "Ordenado":
		for i := 0; i < size; i++ {
			arr[i] = i + 1
		}
	case "Inverso":
		for i := 0; i < size; i++ {
			arr[i] = size - i
		}
	}
	return arr
}

func cloneArray(src []int) []int {
	dst := make([]int, len(src))
	copy(dst, src)
	return dst
}