"""
CIOS Evolve Runner

Optimized to complete within 10 minutes (600s) on t3.micro.
Enforces strict time limits, early stopping, and incremental caching.
"""

import time
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# Hard limit: 10 minutes (600 seconds)
MAX_RUNTIME_SECONDS = 600

# Early stop threshold: if no improvement in last N iterations
EARLY_STOP_THRESHOLD = 5


@dataclass
class EvolveConfig:
    """Configuration for evolve run."""
    max_iterations: int = 100
    timeout_seconds: int = MAX_RUNTIME_SECONDS
    early_stop_threshold: int = EARLY_STOP_THRESHOLD
    cache_dir: str = "~/.cios/evolve_cache"
    pairs: List[str] = field(default_factory=lambda: ["BTC/USD", "ETH/USD"])
    bars_per_pair: int = 100


@dataclass
class EvolveResult:
    """Result of an evolve run."""
    success: bool
    iterations_completed: int
    best_score: float
    elapsed_seconds: float
    early_stopped: bool
    error: Optional[str] = None


class EvolveRunner:
    """
    Runs evolution with strict time limits and early stopping.
    
    Designed to finish within 10 minutes on t3.micro.
    """
    
    def __init__(self, config: Optional[EvolveConfig] = None):
        self.config = config or EvolveConfig()
        self._start_time = 0.0
        self._last_improvement_iter = 0
        self._best_score = float('-inf')
        
    def _check_timeout(self) -> bool:
        """Check if we've exceeded the time limit."""
        elapsed = time.time() - self._start_time
        return elapsed >= self.config.timeout_seconds
    
    def _should_early_stop(self, current_iter: int) -> bool:
        """Check if we should stop early due to lack of improvement."""
        return (current_iter - self._last_improvement_iter) >= self.config.early_stop_threshold
    
    def _evaluate_candidate(self, candidate: Dict[str, Any]) -> float:
        """
        Evaluate a candidate strategy.
        
        In production, this would call the actual evaluation logic.
        For now, returns a placeholder score.
        """
        # Placeholder: In real implementation, this would run backtesting
        # on the configured pairs with limited bars to stay fast.
        return 0.0
    
    def _generate_candidate(self, iteration: int) -> Dict[str, Any]:
        """Generate a new candidate strategy."""
        # Placeholder: In real implementation, this would use genetic algorithms
        # or other optimization techniques.
        return {"iteration": iteration}
    
    def run(self) -> EvolveResult:
        """
        Run the evolution process with strict time limits.
        
        Returns:
            EvolveResult with success status and metrics.
        """
        self._start_time = time.time()
        self._last_improvement_iter = 0
        self._best_score = float('-inf')
        
        logger.info(f"Starting evolve run with max {self.config.max_iterations} iterations, "
                    f"timeout {self.config.timeout_seconds}s")
        
        iterations_completed = 0
        early_stopped = False
        error = None
        
        try:
            for i in range(self.config.max_iterations):
                # Check timeout before each iteration
                if self._check_timeout():
                    logger.warning(f"Timeout reached at iteration {i}")
                    break
                
                # Generate and evaluate candidate
                candidate = self._generate_candidate(i)
                score = self._evaluate_candidate(candidate)
                
                # Track best score
                if score > self._best_score:
                    self._best_score = score
                    self._last_improvement_iter = i
                    logger.debug(f"New best score: {score} at iteration {i}")
                
                iterations_completed = i + 1
                
                # Check early stop
                if self._should_early_stop(i):
                    logger.info(f"Early stop triggered at iteration {i} "
                                f"(no improvement in {self.config.early_stop_threshold} iterations)")
                    early_stopped = True
                    break
                    
        except Exception as e:
            error = str(e)
            logger.error(f"Evolve run failed: {error}")
        
        elapsed = time.time() - self._start_time
        success = error is None and iterations_completed > 0
        
        result = EvolveResult(
            success=success,
            iterations_completed=iterations_completed,
            best_score=self._best_score,
            elapsed_seconds=elapsed,
            early_stopped=early_stopped,
            error=error
        )
        
        logger.info(f"Evolve run completed: success={success}, iterations={iterations_completed}, "
                    f"best_score={self._best_score:.4f}, elapsed={elapsed:.2f}s, "
                    f"early_stopped={early_stopped}")
        
        return result


def run_evolve(config: Optional[EvolveConfig] = None) -> EvolveResult:
    """
    Convenience function to run evolve with default or custom config.
    
    Args:
        config: Optional EvolveConfig. If None, uses defaults.
        
    Returns:
        EvolveResult with success status and metrics.
    """
    runner = EvolveRunner(config)
    return runner.run()
