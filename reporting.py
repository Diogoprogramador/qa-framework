"""
Módulo de relatórios para QA Framework
"""

import json
import csv
import time
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path
from .core import TestResult, TestStatus


class ReportGenerator:
    """Gerador de relatórios de testes"""
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_json_report(self, results: List[TestResult], filename: Optional[str] = None) -> str:
        """Gera relatório em formato JSON"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_report_{timestamp}.json"
        
        report_data = {
            "timestamp": datetime.now().isoformat(),
            "summary": self._calculate_summary(results),
            "tests": []
        }
        
        for result in results:
            test_data = {
                "name": result.name,
                "status": result.status.value,
                "duration": result.duration,
                "message": result.message,
                "error": result.error,
                "traceback": result.traceback,
                "metadata": result.metadata
            }
            report_data["tests"].append(test_data)
        
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return str(filepath)
    
    def generate_html_report(self, results: List[TestResult], filename: Optional[str] = None) -> str:
        """Gera relatório em formato HTML"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_report_{timestamp}.html"
        
        summary = self._calculate_summary(results)
        
        html_content = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatório de Testes QA</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background-color: #f5f5f5; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
        .summary {{ display: flex; gap: 20px; margin-bottom: 20px; }}
        .summary-item {{ background-color: #e9ecef; padding: 15px; border-radius: 5px; text-align: center; flex: 1; }}
        .passed {{ background-color: #d4edda; color: #155724; }}
        .failed {{ background-color: #f8d7da; color: #721c24; }}
        .error {{ background-color: #f8d7da; color: #721c24; }}
        .skipped {{ background-color: #fff3cd; color: #856404; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
        .status-passed {{ color: #155724; font-weight: bold; }}
        .status-failed {{ color: #721c24; font-weight: bold; }}
        .status-error {{ color: #721c24; font-weight: bold; }}
        .status-skipped {{ color: #856404; font-weight: bold; }}
        .error-details {{ background-color: #f8d7da; padding: 10px; border-radius: 3px; font-family: monospace; font-size: 12px; }}
        .duration {{ text-align: right; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Relatório de Testes QA Framework</h1>
        <p>Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</p>
    </div>
    
    <div class="summary">
        <div class="summary-item">
            <h3>Total</h3>
            <h2>{summary['total']}</h2>
        </div>
        <div class="summary-item passed">
            <h3>Passados</h3>
            <h2>{summary['passed']}</h2>
        </div>
        <div class="summary-item failed">
            <h3>Falhados</h3>
            <h2>{summary['failed']}</h2>
        </div>
        <div class="summary-item error">
            <h3>Erro</h3>
            <h2>{summary['error']}</h2>
        </div>
        <div class="summary-item skipped">
            <h3>Pulados</h3>
            <h2>{summary['skipped']}</h2>
        </div>
        <div class="summary-item">
            <h3>Taxa de Sucesso</h3>
            <h2>{summary['success_rate']:.1f}%</h2>
        </div>
        <div class="summary-item">
            <h3>Duração Total</h3>
            <h2>{summary['total_duration']:.2f}s</h2>
        </div>
    </div>
    
    <table>
        <thead>
            <tr>
                <th>Teste</th>
                <th>Status</th>
                <th>Duração</th>
                <th>Mensagem</th>
            </tr>
        </thead>
        <tbody>
"""
        
        for result in results:
            status_class = f"status-{result.status.value}"
            html_content += f"""
            <tr>
                <td>{result.name}</td>
                <td class="{status_class}">{result.status.value.upper()}</td>
                <td class="duration">{result.duration:.3f}s</td>
                <td>{result.message}</td>
            </tr>
"""
            
            if result.error:
                html_content += f"""
            <tr>
                <td colspan="4">
                    <div class="error-details">
                        <strong>Erro:</strong> {result.error}<br>
                        <strong>Traceback:</strong><br>
                        <pre>{result.traceback}</pre>
                    </div>
                </td>
            </tr>
"""
        
        html_content += """
        </tbody>
    </table>
</body>
</html>
"""
        
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(filepath)
    
    def generate_csv_report(self, results: List[TestResult], filename: Optional[str] = None) -> str:
        """Gera relatório em formato CSV"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_report_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['name', 'status', 'duration', 'message', 'error']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for result in results:
                writer.writerow({
                    'name': result.name,
                    'status': result.status.value,
                    'duration': result.duration,
                    'message': result.message,
                    'error': result.error or ''
                })
        
        return str(filepath)
    
    def generate_console_report(self, results: List[TestResult]) -> str:
        """Gera relatório para console"""
        summary = self._calculate_summary(results)
        
        report_lines = [
            "=" * 60,
            "RELATÓRIO DE TESTES QA FRAMEWORK",
            "=" * 60,
            f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            "",
            "RESUMO:",
            f"  Total:        {summary['total']}",
            f"  Passados:     {summary['passed']}",
            f"  Falhados:    {summary['failed']}",
            f"  Erro:        {summary['error']}",
            f"  Pulados:     {summary['skipped']}",
            f"  Taxa Sucesso: {summary['success_rate']:.1f}%",
            f"  Duração:     {summary['total_duration']:.2f}s",
            "",
            "DETALHES:",
            "-" * 60
        ]
        
        for result in results:
            status_symbol = {
                TestStatus.PASSED: "✓",
                TestStatus.FAILED: "✗",
                TestStatus.ERROR: "E",
                TestStatus.SKIPPED: "S"
            }.get(result.status, "?")
            
            report_lines.append(
                f"{status_symbol} [{result.status.value.upper():7}] {result.name} "
                f"({result.duration:.3f}s)"
            )
            
            if result.message:
                report_lines.append(f"    → {result.message}")
            
            if result.error:
                report_lines.append(f"    ERROR: {result.error}")
        
        report_lines.extend(["=" * 60, ""])
        
        return "\n".join(report_lines)
    
    def generate_junit_xml(self, results: List[TestResult], filename: Optional[str] = None) -> str:
        """Gera relatório em formato JUnit XML"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_report_{timestamp}.xml"
        
        summary = self._calculate_summary(results)
        
        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="QA Framework Tests" 
           tests="{summary['total']}" 
           failures="{summary['failed']}" 
           errors="{summary['error']}" 
           skipped="{summary['skipped']}" 
           time="{summary['total_duration']:.3f}">
"""
        
        for result in results:
            xml_content += f"""
    <testcase name="{result.name}" classname="QA_Framework" time="{result.duration:.3f}">
"""
            
            if result.status == TestStatus.FAILED:
                xml_content += f"""
        <failure message="{result.message}">
            {result.error or ''}
        </failure>
"""
            elif result.status == TestStatus.ERROR:
                xml_content += f"""
        <error message="{result.message}">
            {result.error or ''}
            {result.traceback or ''}
        </error>
"""
            elif result.status == TestStatus.SKIPPED:
                xml_content += f"""
        <skipped message="{result.message}" />
"""
            
            xml_content += "    </testcase>\n"
        
        xml_content += "</testsuite>"
        
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(xml_content)
        
        return str(filepath)
    
    def _calculate_summary(self, results: List[TestResult]) -> Dict[str, Any]:
        """Calcula resumo dos resultados"""
        if not results:
            return {
                'total': 0,
                'passed': 0,
                'failed': 0,
                'error': 0,
                'skipped': 0,
                'success_rate': 0.0,
                'total_duration': 0.0
            }
        
        total = len(results)
        passed = sum(1 for r in results if r.status == TestStatus.PASSED)
        failed = sum(1 for r in results if r.status == TestStatus.FAILED)
        error = sum(1 for r in results if r.status == TestStatus.ERROR)
        skipped = sum(1 for r in results if r.status == TestStatus.SKIPPED)
        total_duration = sum(r.duration for r in results)
        
        return {
            'total': total,
            'passed': passed,
            'failed': failed,
            'error': error,
            'skipped': skipped,
            'success_rate': (passed / total * 100) if total > 0 else 0.0,
            'total_duration': total_duration
        }
    
    def generate_all_formats(self, results: List[TestResult]) -> Dict[str, str]:
        """Gera relatórios em todos os formatos"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        return {
            'json': self.generate_json_report(results, f"test_report_{timestamp}.json"),
            'html': self.generate_html_report(results, f"test_report_{timestamp}.html"),
            'csv': self.generate_csv_report(results, f"test_report_{timestamp}.csv"),
            'xml': self.generate_junit_xml(results, f"test_report_{timestamp}.xml")
        }
