"""Модуль для генерации графиков с помощью matplotlib."""
import os
from typing import Dict

import matplotlib.pyplot as plt
import pandas as pd

class PlotGenerator:
    """Класс для генерации графиков анализа аудиофайлов."""

    @staticmethod
    def create_duration_plot(sorted_df: pd.DataFrame, output_path: str) -> None:
        """
        Создает график длительности аудиофайлов для отсортированных данных.

        Args:
            sorted_df: Отсортированный DataFrame с данными об аудиофайлах
            output_path: Путь для сохранения графика

        Raises:
            ValueError: Если DataFrame не содержит необходимые колонки
            Exception: Если произошла ошибка при создании графика
        """
        if 'duration_seconds' not in sorted_df.columns:
            raise ValueError("DataFrame не содержит колонку 'duration_seconds'")

        try:
            sorted_df_reset = sorted_df.reset_index(drop=True)
            
            plt.figure(figsize=(12, 6))
            plt.plot(sorted_df_reset.index, sorted_df_reset['duration_seconds'], 
                    marker='o', linewidth=2, markersize=4, alpha=0.7, color='blue')
            
            plt.title('Распределение длительности аудиофайлов (отсортировано по возрастанию)', 
                     fontsize=14, fontweight='bold')
            plt.xlabel('Порядковый номер файла в отсортированном списке', fontsize=12)
            plt.ylabel('Длительность (секунды)', fontsize=12)
            plt.grid(True, alpha=0.3)
            
            total_files = len(sorted_df_reset)
            min_duration = sorted_df_reset['duration_seconds'].min()
            max_duration = sorted_df_reset['duration_seconds'].max()
            plt.text(0.02, 0.98, f'Всего файлов: {total_files}\nМин: {min_duration}с, Макс: {max_duration}с', 
                    transform=plt.gca().transAxes, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
            
            plt.tight_layout()
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
        except Exception as e:
            raise Exception(f"Ошибка при создании графика длительности: {e}")

    @staticmethod
    def create_histogram_plot(hist_data: Dict[str, int], output_path: str, bin_count: int = 10) -> None:
        """
        Создает гистограмму распределения длительности аудиофайлов.

        Args:
            hist_data: Словарь с диапазонами и количеством файлов
            output_path: Путь для сохранения графика
            bin_count: Количество диапазонов (бинов)

        Raises:
            Exception: Если произошла ошибка при создании графика
        """
        try:
            ranges = list(hist_data.keys())
            counts = list(hist_data.values())
            
            plt.figure(figsize=(14, 8))
            
            bars = plt.bar(ranges, counts, color='skyblue', edgecolor='black', alpha=0.7)
            
            for bar, count in zip(bars, counts):
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                        f'{count}', ha='center', va='bottom', fontsize=10)
            
            plt.title(f'Гистограмма распределения длительности аудиофайлов\n(Количество диапазонов: {bin_count})', 
                     fontsize=16, fontweight='bold')
            plt.xlabel('Диапазон длительности (секунды)', fontsize=14)
            plt.ylabel('Количество файлов', fontsize=14)
            plt.grid(True, alpha=0.3, axis='y')
            
            plt.xticks(rotation=45, ha='right')
            
            total_files = sum(counts)
            max_count = max(counts)
            min_count = min(counts)
            
            plt.text(0.02, 0.98, 
                    f'Всего файлов: {total_files}\n'
                    f'Макс в диапазоне: {max_count}\n'
                    f'Мин в диапазоне: {min_count}', 
                    transform=plt.gca().transAxes, 
                    verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
                    fontsize=11)
            
            plt.tight_layout()
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
        except Exception as e:
            raise Exception(f"Ошибка при создании гистограммы: {e}")