package seal

import "testing"

func TestSimulationStep(t *testing.T) {
	if step := SimStep(0); step != 0 {
		t.Fail()
	}
}
