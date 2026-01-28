# Requirements Document

## Introduction

本文档定义了中英文学习助手应用的数据集管理功能需求。该功能允许用户在导入Word文档时为数据集命名，并在学习时选择特定的数据集进行学习，从而实现对不同批次学习内容的有效管理和组织。

## Glossary

- **System**: 中英文学习助手应用
- **User**: 使用该应用进行中英文学习的用户
- **Dataset**: 数据集，一组具有相同来源或主题的词条集合
- **Entry**: 词条，包含中文和英文内容的学习单元
- **Import Operation**: 导入操作，从Word文档中读取并保存词条到数据库的过程
- **Learning Session**: 学习会话，用户进行学习练习的一次完整过程
- **Dataset Selector**: 数据集选择器，用于选择特定数据集的UI组件

## Requirements

### Requirement 1

**User Story:** 作为用户，我希望在导入Word文档时能够为数据集命名，以便区分不同批次或主题的学习内容

#### Acceptance Criteria

1. WHEN THE User initiates an Import Operation, THE System SHALL display a dialog prompting for a dataset name
2. THE System SHALL pre-fill the dataset name input field with the imported file name as the default value
3. THE System SHALL display a list of existing dataset names in the dialog for reference
4. WHEN THE User provides a dataset name, THE System SHALL associate all imported entries with the specified dataset name
5. WHEN THE User cancels the dataset name input, THE System SHALL use the file name as the default dataset name

### Requirement 2

**User Story:** 作为用户，我希望能够查看所有已有的数据集列表，以便了解我已经导入了哪些学习内容

#### Acceptance Criteria

1. THE System SHALL display a Dataset Selector component on the main window
2. THE Dataset Selector SHALL show "全部" as the first option to represent all datasets
3. THE Dataset Selector SHALL list all existing dataset names in alphabetical order
4. WHEN THE System has no datasets, THE Dataset Selector SHALL only show the "全部" option
5. WHEN a new dataset is imported, THE System SHALL automatically update the Dataset Selector to include the new dataset name

### Requirement 3

**User Story:** 作为用户，我希望能够选择特定的数据集进行学习，以便专注于某一批次或主题的内容

#### Acceptance Criteria

1. WHEN THE User selects a dataset from the Dataset Selector, THE System SHALL filter all learning content to show only entries from the selected dataset
2. WHEN THE User selects "全部", THE System SHALL display entries from all datasets
3. WHEN THE User starts a Learning Session, THE System SHALL only include entries from the currently selected dataset
4. WHEN THE User switches datasets, THE System SHALL update the statistics display to reflect only the selected dataset
5. THE System SHALL preserve the dataset selection when the User navigates between different views

### Requirement 4

**User Story:** 作为用户，我希望统计信息能够反映当前选择的数据集，以便准确了解特定数据集的学习进度

#### Acceptance Criteria

1. WHEN a dataset is selected, THE System SHALL display the total entry count for only the selected dataset
2. WHEN a dataset is selected, THE System SHALL display the learned entry count for only the selected dataset
3. WHEN a dataset is selected, THE System SHALL display the error entry count for only the selected dataset
4. WHEN a dataset is selected, THE System SHALL calculate and display the learning progress percentage based only on the selected dataset
5. WHEN "全部" is selected, THE System SHALL display statistics aggregated across all datasets

### Requirement 5

**User Story:** 作为用户，我希望能够为同一个数据集多次导入内容，以便向现有数据集添加新的词条

#### Acceptance Criteria

1. WHEN THE User imports a document with an existing dataset name, THE System SHALL add the new entries to the existing dataset
2. THE System SHALL not create duplicate entries when importing to an existing dataset
3. WHEN import to an existing dataset completes, THE System SHALL display the total number of entries added
4. THE System SHALL maintain the existing learning progress and error counts for entries already in the dataset
5. WHEN THE User provides a new dataset name, THE System SHALL create a new dataset with the imported entries
