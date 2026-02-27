"""Comparison and analysis utilities"""

from dataclasses import dataclass
from pathlib import Path

from ..core.base import OCRResult


@dataclass
class ComparisonResult:
    """Result of comparing multiple OCR strategies"""

    text: dict[str, str]
    strategy_names: list[str]
    lengths: dict[str, int]
    words: dict[str, int]


class OCRComparison:
    """Utility for comparing different OCR strategies"""

    @staticmethod
    def compare_strategies(results: list[OCRResult]) -> ComparisonResult:
        """
        Compare multiple OCR results.

        Args:
            results: List of OCRResult objects from different strategies

        Returns:
            ComparisonResult with statistics
        """
        text_by_strategy = {r.strategy_name: r.text for r in results}
        strategy_names = [r.strategy_name for r in results]

        lengths = {name: len(text) for name, text in text_by_strategy.items()}
        words = {name: len(text.split()) for name, text in text_by_strategy.items()}

        return ComparisonResult(
            text=text_by_strategy,
            strategy_names=strategy_names,
            lengths=lengths,
            words=words,
        )

    @staticmethod
    def save_results(
        results: list[OCRResult], output_dir: str | Path, prefix: str = "ocr_results"
    ) -> dict[str, Path]:
        """
        Save OCR results to files.

        Args:
            results: List of OCRResult objects
            output_dir: Directory to save results
            prefix: Prefix for output files

        Returns:
            Dictionary mapping strategy names to output file paths
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        saved_paths = {}

        # Group results by strategy
        by_strategy = {}
        for result in results:
            if result.strategy_name not in by_strategy:
                by_strategy[result.strategy_name] = []
            by_strategy[result.strategy_name].append(result)

        # Save each strategy
        for strategy_name, strategy_results in by_strategy.items():
            safe_name = strategy_name.lower().replace(" ", "_")
            output_path = output_dir / f"{prefix}_{safe_name}.txt"

            # Concatenate all pages from same strategy
            with open(output_path, "w", encoding="utf-8") as f:
                for result in strategy_results:
                    page_num = result.metadata.get("page_num", "?") if result.metadata else "?"
                    # Add page separator
                    if page_num != "?":
                        f.write(f"\n{'='*60}\nPAGE {page_num}\n{'='*60}\n\n")
                    f.write(result.text)
                    if page_num != "?":
                        f.write("\n")

            saved_paths[strategy_name] = output_path

        return saved_paths

    @staticmethod
    def print_comparison(
        results: list[OCRResult],
        show_text: bool = False,
        max_chars: int = 200,
    ) -> None:
        """
        Pretty-print OCR comparison using rich.

        Args:
            results: List of OCRResult objects
            show_text: Whether to show extracted text
            max_chars: Max characters to show when show_text=True
        """
        try:
            from rich.console import Console
            from rich.table import Table

            console = Console()

            # Comparison table
            table = Table(title="OCR Results Comparison")
            table.add_column("Strategy", style="cyan")
            table.add_column("Char Count", justify="right", style="magenta")
            table.add_column("Word Count", justify="right", style="magenta")
            if any(r.confidence for r in results):
                table.add_column("Confidence", justify="right", style="green")

            for result in results:
                row = [
                    result.strategy_name,
                    str(len(result.text)),
                    str(len(result.text.split())),
                ]
                if result.confidence is not None:
                    row.append(f"{result.confidence:.2%}")
                table.add_row(*row)

            console.print(table)

            # Show text samples if requested
            if show_text:
                for result in results:
                    truncated = (
                        result.text[:max_chars] + "..."
                        if len(result.text) > max_chars
                        else result.text
                    )
                    console.print(f"\n[bold]{result.strategy_name}[/bold]:")
                    console.print(truncated)
        except ImportError:
            # Fallback if rich is not available
            print("OCR Results Comparison")
            print("=" * 60)
            for result in results:
                print(f"{result.strategy_name}: {len(result.text)} chars, {len(result.text.split())} words")
