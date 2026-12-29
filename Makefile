PYTHON ?= python3
AST_FLAGS ?=
ARCHIVE ?= course-notes.zip

BUILD := $(PYTHON) scripts/build_notes.py
NOTES := $(shell $(BUILD) --list)
MATLAB_NOTES := $(shell $(BUILD) --list --matlab-only)
ifeq ($(strip $(NOTES)),)
$(error Cannot list courses with $(BUILD) --list)
endif

# Combined targets share the same atlas, PDF and SyncTeX files.
.NOTPARALLEL:
.PHONY: help all archive build-check atlas matlab matlab-plan ast-data ast-check ast-prepare
.PHONY: $(NOTES) $(addsuffix -atlas,$(NOTES)) $(addsuffix -matlab,$(MATLAB_NOTES))
.PHONY: $(addsuffix -matlab-plan,$(MATLAB_NOTES))

help:
	@echo "课程缩写    $(NOTES)"
	@echo "make qm sm         按需更新插图，编译图册和正文并检查排版"
	@echo "make all           编译全部课程并检查排版"
	@echo "make archive       编译全部课程并打包到 $(ARCHIVE)"
	@echo "make qm-atlas      只编译指定卷的 TikZ 图册，全部图册用 make atlas"
	@echo "make qm-matlab-plan  预览待重画脚本和原因，全部课程用 make matlab-plan"
	@echo "make qm-matlab     强制重画该卷 MATLAB 插图，全部重画用 make matlab"
	@echo "使用 MATLAB 的卷    $(MATLAB_NOTES)"
	@echo "make build-check   测试增量构建和排版检查规则"
	@echo "make ast-data      更新天文学数据"
	@echo "make ast-check     核对天文学生成物并运行测试"

$(NOTES):
	$(BUILD) $@

$(addsuffix -atlas,$(NOTES)):
	$(BUILD) --atlas-only $(@:-atlas=)

$(addsuffix -matlab-plan,$(MATLAB_NOTES)):
	@$(BUILD) --matlab-plan $(@:-matlab-plan=)

matlab-plan:
	@$(BUILD) --matlab-plan

$(addsuffix -matlab,$(MATLAB_NOTES)):
	$(BUILD) --matlab-only $(@:-matlab=)

all:
	$(BUILD)

build-check:
	$(PYTHON) -B -m unittest discover -s scripts

archive: build-check
	$(BUILD) --archive "$(ARCHIVE)" $(if $(TEX_CACHE),--cache-dir "$(TEX_CACHE)")

atlas:
	$(BUILD) --atlas-only

matlab:
	$(BUILD) --matlab-only

# Keep a standalone ast-check read-only, including when a rebuild is needed.
all archive atlas ast ast-atlas: ast-prepare
ast-prepare: ast-data
	$(MAKE) ast-check

ast-data:
	$(PYTHON) Astronomy/analysis/build.py $(AST_FLAGS)

ast-check:
	$(PYTHON) Astronomy/analysis/build.py --check $(AST_FLAGS)
	$(PYTHON) -B -m unittest discover -s Astronomy/analysis
