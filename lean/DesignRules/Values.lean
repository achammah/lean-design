/-!
# DesignRules.Values: every value that a rule sets, named once

A value is a number, a range or a set that a rule sets. It is written ONCE, here. A sentence does not hold
the number as loose words: it cites the value, and the kernel proves that the words of the citation show
the numbers of the value. Two values on the same thing whose scopes overlap must agree, or one must name
the other, directly or through a chain, as the value it refines. The kernel proves the exact list of those that do not.
-/

namespace DesignRules

/-- Where a value applies. `any` overlaps every other scope. -/
inductive Scope where
  | any | appScreen | page | phone
  deriving DecidableEq

/-- How the numbers of a value are meant. -/
inductive Rel where
  | atLeast | atMost | between | exactly | about | under | oneOf | never
  deriving DecidableEq

/-- `norm`: the pass line that a rule sets. `target`: members of a set that a rung above the pass line names. -/
inductive Role where
  | norm | target
  deriving DecidableEq

/-- The thing that a value measures. Two rules that speak of the same thing name the same quantity. -/
inductive Quantity where
  | accentColorsPerScreen | accretionOwners | accretionTimePeriods | activeVoiceShare | adjacentStepMin | adjacentTargetGap
  | affirmativeClickRate | anchorVisibleShare | auditedTopTasks | avoidableExciseCount | beautyEaseCorrelation | blankInterval
  | bodyLineHeight | bodyTextSize | bodyTextSizePt | boldLargeTextSizePt | borderLightnessStep | borderWidthFix
  | brightnessMaxHueAngles | bulkUndoEntries | buriedItemPositionRange | buttonHeightScale | cancelEffectDelay | cancelableOperationDuration
  | categoricalSeriesThreshold | centeredBlockLines | clicksToHome | competingNearEqualElements | componentNaturalWidth | consequentialItemPosition
  | contrastGapActiveVsInactive | criticalItemMidEndOffset | criticalItemMidStart | defaultMainHueBand | denseSpacingBand | depthCuesPerControl
  | depthCuesPerPanel | dialogActionableOptions | differentiatorsPerRow | differingVisualChannelsConfirmButtons | distinctSpacingValueCount | edgeCaseStrings
  | emphasizedElementShare | equalTreatmentCollisions | equalWeightLabelValueFields | errorDialogChecklistParts | errorDialogChecklistPartsMet | errorDialogsAutoCorrectable
  | exceptionalValueEncodingChannels | explicitConfirmationSteps | extractedMovesPerReference | facetOptionSetSize | faultAttributingTokens | featureRichMenuItems
  | feedbackTierCount | fieldFocusRingWidth | figureGroundCues | figureGroundCuesSatisfied | filterCombinedConditions | filterCriteriaMet
  | filterQualityCriteria | firstImpressionTime | focalPointsOutsideReadingPath | focusRingOffset | focusRingWidth | fontSizeRatioOnComponent
  | fontWeightCount | fontWeightCountForLever | fontWeightCountOnComponent | fontWeights | formatVariantsAccepted | formatsPerDatum
  | frequentActionTaps | frequentTasksRequiringModal | glanceAnswerTime | globalControlEdgeMargin | globalControlEdgeSides | gradeLevelTolerance
  | gradientHueSpan | greyHueCool | greyHueWarm | greySaturation | greySaturationBand | greyShadeCount
  | greyShadeCountForLever | greyShadeCountOnComponent | gridEdgeXValues | groupCueItemCount | groupGapRatio | groupingCuesPerParent
  | guidanceExamples | headlineBodyRatio | headlineLineHeight | headlineSizeThreshold | headlineWinningChannels | heroFigureToBodyRatio
  | heroNamingSeconds | hintSizeGap | hitAreaSize | hueRotationDegrees | huesPerCategoricalDimension | iconSidePaddingReduction
  | iconStrokeBesideMediumText | iconStrokeBesideRegularText | iconUpscaleFactor | identicalTreatmentDataPoints | indicatorRequiredLatency | initialEqualWeightOptions
  | inkColor | instantLatency | instructionSentences | instructionWordReduction | interactiveAckLatency | internalConceptLeaks
  | labelToBodyRatio | largeTextSizePt | largeTextThresholdPx | largestTextToBodyRatio | latencyPercentile | laterStepControlsEarly
  | laterStepStart | layoutShift | leadingOverSize | legendRoundTrips | leversDifferingPerUnequalPair | lightWeightMinSize
  | lightnessMidpoint | lineLength | listItemsForPositionRule | listItemsNeedingDifferentiator | locationIndicatorChannels | longDashes
  | longWaitLatency | loudLinkCount | mappingTwistAngle | maximalCutRecovery | meaningsPerElement | memoryChunkCount
  | memoryChunkSize | memoryChunkSpan | mergedSeriesFail | metricComparators | modalNestingDepthNested | modalTerminatingButtons
  | navComparedDeepLevel | navItemCountMythFlag | navItemsNeedingGroups | navLabelTokenOverlapPct | navLowerLevelsKeepingSystem | navPagesSampled
  | navReferenceLevel | nearDuplicateGap | nearDuplicatePairCount | nearDuplicateTolerance | nearMissProperties | nearlyTouchingTargetCount
  | nestedModalOccurrences | neutralAreaShare | noiseCategoriesPresent | nonHoverDifferentiators | nonTextContrast | oppositeIntentTargetGap
  | optimalLineLength | orientationDifference | outlierSearchOrder | outlierTableValues | overlayStepsWithoutExit | paddingReductionProbe
  | pageTitleToBodyRatio | paragraphWidth | peerCardGroupSize | peerOptionsInSet | persistentUtilityCount | personalityAxesConsistent
  | pieParts | pinnedOverlayIntersections | pliancyStates | preattentiveVariables | predictedScreenOrdinal | primaryHueCount
  | primaryTargetSize | primaryWeightActionsInPanel | priorityMarkersInSet | progressBarLatency | progressMapFlowSteps | propositionalDensity
  | radialReferenceSpacing | radialTickIncrement | rapidInputCount | rareActionTaps | rareControlUseFrequency | rareControlsAtFullWeight
  | readTextOpacity | readabilitySampleWords | readingContrastPercent | recalledValues | recurringVisualWords | redundantEncodingChannels
  | regionWeightRatio | registerSwings | rejectedSuggestions | relatedPaletteColors | removableElementsPerScreen | removableSentences
  | repeatedObjects | revealedFieldGroups | reviewFixtureItemCount | roleDeviationCount | salesWords | sampledContainerCount
  | sampledScreens | sampledSpacingValueCount | scaleStepCount | scaleStepGrowth | screensShownToReviewer | screenshotTextSize
  | secondaryActionsPerView | secondaryElementsPerScreen | selectedItemCues | sentenceShapedLabels | seriesPerChart | setPhrases
  | shadeScaleStepsPlotted | shadesPerHueScale | shadesPerSemanticScale | shadowScaleSteps | shippedLanguages | siblingScreensInventoried
  | sideBarMinWidth | sizeCount | sizeRatioBetweenImportanceTiers | solidPrimaryFillsPerView | solidShadowBlur | sortableTableRows
  | spacingScale | spaciousSpacingBand | spokenStyleLabels | stagedReleaseCycles | standardSpacingBand | stateDistinguishingChannels
  | statusAccentHueGap | storyElements | storyElementsPresent | styleDimensionsDiffering | subtleCueLatency | tableRowLength
  | taglineWords | testPercentileBand | textContrastLarge | textContrastLargeAAA | textContrastNormal | textContrastNormalAAA
  | textExpansionFactor | textSizeFloor | thirdsIntersections | tierPickerOptions | tileFigureToBodyRatio | titleToBodyRatio
  | tokenMatchPct | topCompetitorsChecked | topEmphasisElementsPerScreen | topLevelCategoriesVisible | topLevelNavItems | totalLinkCount
  | transitionDuration | treatmentsPerRole | trunkItemLocateSeconds | typefaceCount | undoStackDepth | unechoedSecondaryFacts
  | universalIconSetSize | unrelatedEffectsPerControl | unresolvedLabelValuePairs | unstructuredListItems | viewportWidthStretch | visibleListTrimCount
  | visualRankOfTopImportanceDefect | waitIndicatorLatency | wayfindingDepthLevels | wayfindingElementCount | wayfindingElementsOnDeepState | wideMeasureLineHeight
  | wideMeasureThreshold | strongColourTextShare | accentStateAreaShare | mutedColourSaturation | selectedRowAccentTint | secondTextTierOpacity | letterSpacingOfSpacedCapitals
  | tightHeadingSizeThreshold | letterSpacingOfLargeHeading | separatorLineStrength | tableRowHeight | tableCellPadding | nestedRadiusPaddingLimit | disabledControlOpacity
  deriving DecidableEq

inductive ValueId where
  | affordTopCompetitors | affordStagedReleaseCycles | affordNonHoverDifferentiators | affordStyleDimensionsDiffer | affordStyleDimensionsDifferTarget | affordStateChannelsTarget
  | affordPliancyStates | affordHitAreaTouch | affordHitAreaPointer | affordHitAreaAbsolute | affordTargetGap | affordOppositeGap
  | affordEdgeMargin | affordEdgeSides | affordMappingTwist | affordEffectsPerControl | affordUniversalIcons | affordButtonHeights
  | affordSecondaryActions | affordPrimaryFills | affordClicksToHome | affordWayfindingDepth | craftFirstImpressionMs | craftBeautyEaseCorrelation
  | craftSpacingSampleMin | craftSpacingScale | craftAxesConsistent | craftGradientHueSpan | craftPropositionalDensity | craftMeaningsPerElement
  | craftIconUpscaleChunky | craftIconUpscaleMax | craftScreenshotTextMin | craftExtractedMovesMin | craftIconStrokeRegular | craftIconStrokeMedium
  | colorRelatedSetMin | colorGreyShades | colorGreyShadesPass | colorPrimaryHueCount | colorPrimaryShades | colorSemanticShades
  | colorAccentMax | colorAccentTarget | colorNeutralShareApp | colorLightnessMid | colorHueRotationRule | colorHueRotationMax
  | colorShadeScaleTest | colorGreySatNever | colorGreySatBand | colorGreyHueCool | colorGreyHueWarm | colorInkNever
  | colorTextOpacityMin | colorTextContrastNormal | colorTextContrastLarge | colorNormalTextPx | colorLargeTextPt | colorBoldTextPt
  | colorTextContrastNormalAAA | colorTextContrastLargeAAA | colorReadingContrast | colorBrightHueAngles | colorNonTextContrast | colorSeriesMin
  | colorChannelsFail | colorChannelsMin | colorMergedFail | colorStatusHueGap | colorHuesDimRule | colorHuesDimMax
  | colorHuesDimTarget | colorDefaultHueBand | copyInstructionSentencesMax | copyAuditWordReduction | copySentenceLabels | copyRemovableSentences
  | copyMaxCutRecovery | copyUnechoedSecondaryFacts | copySpokenLabels | copyInternalLeaks | copyRegisterSwings | copySampledScreens
  | copyFaultTokens | copyTaglineWords | copyTaglineWordsOuter | copySalesWords | copySetPhrases | copyLongDashes
  | xconTreatmentsPerRole | xconDeviationCount | xconVisualWords | xconScreensShown | xconPredictedScreen | xconSampleValues
  | xconStepDiffUnder | xconBlockEdges | xconNearMiss | xconTokenMatch | xconLabelOverlapMin | xconUtilityItems
  | xconPagesSampled | xconFormatsPerDatum | xconSiblingScreens | xconLabelOverlapFlag | dataSearchOrder | dataOutlierTableMinValues
  | dataPreattentiveVariables | dataExceptionalEncodingChannelsMin | dataLabelValueRunMax | dataHeadlineChannelsMin | dataComparatorsMin | dataLegendRoundTripsMax
  | dataDirectLabelSeriesMax | dataSortTableMinRows | dataFilterCriteriaCount | dataFilterCriteriaMet | dataFilterCriteriaThreshold | dataFilterCombinedConditionsMin
  | dataRedundantChannelsMin | dataSingleChannelFails | dataCategoricalSeriesMin | dataPieMaxParts | dataSeriesSplitLimit | densRareUseFrequency
  | densInitialOptionsMax | densLaterStepStart | densLaterStepControlsTarget | densMoreRevealGroupsMin | densLeakedLaterStepControlsMax | densRareControlsFullWeightMax
  | densTrimCountNever | densDenseParentSiblingsMin | densGroupGapRatioMin | densGroupingCuesMin | densMemoryChunkCount | densMemoryChunkSize
  | densMemoryChunkSpan | densRemovableTarget | densRemovableMax | densNoiseCategoriesPass | densNoiseCategoriesMax | densFlaggedPairsTarget
  | densPdRedesignMax | densGlanceSecondsMax | densCompetingCtasMin | densCompetingMax | densAccretionPeriodsMin | densAccretionOwnersMin
  | densAvoidableExciseTarget | densInternalLeaksTarget | densFrequentTapsMax | densRareTapsMin | densAuditedTopTasks | depthCuesPerControl
  | depthShadowScaleSteps | depthShadowStepsMin | depthSolidShadowBlur | depthCuesPerPanel | depthDistinguishingDimensions | dialogModalTasksPerSession
  | dialogTerminatingButtons | dialogPrimaryActionsMax | dialogScrollDumpItems | dialogFeatureRichItems | dialogNestingDepth | dialogNestedModalCount
  | dialogAnchorVisible | dialogPinnedIntersections | dialogStepsWithoutExit | dialogCancelableOpSeconds | dialogCancelEffectSeconds | dialogDeepStateLevels
  | dialogWayfindingOnDeep | emptyInstructionSentencesMax | emptyGuidanceExamplesMin | emptyStoryElements | emptyStoryElementsPass | errCatADialogsRemaining
  | errFormatVariantsAccepted | errChecklistParts | errChecklistPartsRung5 | errActionOptions | errConfirmRate | errConfirmSteps
  | errUndoDepth | errBulkUndoEntries | errLongOpSeconds | errCancelSeconds | errCriticalChannels | errStringExpansion
  | feedInstantUnder | feedInstantAtMost | feedSubtleCueAbout | feedSubtleCueAtMost | feedProgressRange | feedProgressAtMost
  | feedLongWaitAbove | feedIndicatorAbove | feedAckLatencyMax | feedResponseTypical | feedAckPercentile | feedTierCount
  | feedWaitAbout | feedWaitAbove | feedClsTest | feedClsPass | feedBlankMax | feedTransitionAbout
  | feedTransitionAtMost | feedRapidInputs | feedFocusRingWidth | feedFocusRingMin | feedFocusRingOffset | feedFieldRing
  | feedStateChannels | formRecallValuesTarget | formEdgeStringsMin | formHintSizeGap | formHintSizeGapNever | formRejectedSuggestions
  | formTierPickerOptionsMax | formRepeatedObjectsMin | formLanguagesMin | gestGroupGapRatioStrict | gestGroupGapRatioPass | gestHueCountMax
  | gestHueCountPass | gestHueCountTarget | gestChunkGroupMinItems | gestGroupingCueCountMin | gestMemoryChunkCount | gestMemoryChunkSize
  | gestNavGroupingMinItems | gestNavMythCutCount | gestOrientationPopoutMin | gestRadialSpacingMin | gestRadialTickIncrement | hierVisualRankDefectMin
  | hierEqualTreatmentCollisionsTarget | hierIdenticalDataPointsFail | hierSizeRatioLeverMin | hierEqualLeversMin | hierSecondaryElementsCount | hierFontSizeRatioFlag
  | hierFontSizeRatioCompressed | hierFontWeightsMax | hierGreyShadesMax | hierFontWeightsLeverMin | hierGreyShadesLeverMin | hierFontWeightsPairTarget
  | hierContrastGapSiblingsFlag | hierLabelValueFieldsMin | hierUnresolvedLabelPairsTarget | hierBorderWiden | hierBorderLightnessStepMax | hierChannelsDifferMin
  | hierLongListItemsMin | hierConsequentialItemPosition | hierBuriedPositions | hierTopEmphasisElementsMax | hierEmphasisShareDilutionBand | hierEmphasisShareMax
  | hierEmphasisShareKrugMax | hierPeerOptionsMin | hierPriorityMarkersMin | hierFocalPointsOutsidePathMax | layRegionWeightRatioMax | layFocalPointsMax
  | layThirdsIntersections | layNaturalWidth | layStretchViewport | layLineLength | layGridEdgeValues | layHeadlineRatioDesktop
  | layHeadlineRatioMobile | layHeadlineRatioMobilePass | layPercentileBand | layTextExpansion | layFigureGroundCues | layFigureGroundCuesMin
  | layLateControlsMax | layLateStepFrom | layPeerCardGridMin | navLocateSeconds | navHeroNamingSeconds | navWayfindingDepth
  | navWayfindingDepthApp | navWayfindingMin | navAppTopItems | navSideBarMinWidth | navTopCategories | navGroupCueItems
  | navGroupSpacingRatio | navFacetSetSize | navUtilityCount | navDiffPageSample | navLocationChannels | navNameMatchOverlap
  | navReferenceLevel | navLowerLevels | navCompareLevel | navFlowMinSteps | methReviewPercentileBounds | methReviewFixtureItemsMin
  | spacePaddingProbe | spaceBandSpacious | spaceBandStandard | spaceBandDense | spaceSampledContainers | spaceStepGrowth
  | spaceSampledValues | spaceDistinctSet | spaceNearDupTol | spaceNearDupPairs | spaceIconPadDelta | spaceGroupRatio
  | spaceTouchFloor | spacePointerFloor | spaceNeverUnder | spaceAdjGap | spaceOppositeGap | spaceNearTouching
  | spaceBigTarget | tableListDiffMinItems | tableDiffPerRowMin | tableSortMinRows | tablePositionMinItems | tableCritEndPosition
  | tableMidPosFrom | tableMidPosToOffset | tableSelectedCuesMin | typoTypefaces | typoSizeCountMax | typoSizeCountApp
  | typoFontWeightsApp | typoFontWeightsNever | typoLightWeightMinSize | typoBodyMinSize | typoBodySizePt | typoTextFloor
  | typoTitleRatio | typoLabelRatio | typoPageTitleRatio | typoTileFigureRatio | typoHeroFigureRatio | typoTopTextRatioMin
  | typoStepMin | typoStepMinApp | typoNearDupGap | typoScaleStepsBest | typoHeadlineLeading | typoHeadlineLeadingBand
  | typoHeadlineLeadingMax | typoBodyLeading | typoWideLeadingMin | typoWideMeasure | typoHeadlineMinSize | typoLeadingOverSize
  | typoCenteredLines | typoLineLength | typoReadingLineLength | typoParagraphWidth | typoParagraphWidthTypical | typoTableRowLength
  | typoReadingContrast | typoLoudLinksMax | typoLinkDenseMax | typoSampleWords | typoGradeTolerance | typoActiveVoiceMin
  | typoFontWeightCount | typoFontWeightCountBest | colorStrongTextShareMax | colorAccentAreaShareMax | craftMutedSaturationBand | tableSelectedTint | colorSecondTextTier
  | typoCapsSpacing | typoTightHeadingMin | typoHeadingSpacing | gestDividerStrength | tableRowStandard | tableRowDense | tableCellPadding | spaceRadiusPaddingLimit
  | affordDisabledOpacity
  deriving DecidableEq

structure Value where
  q : Quantity
  scope : Scope
  rel : Rel
  /-- Every accepted way of writing the numbers, each as its digit runs: `400 to 600` is `[400, 600]`. -/
  forms : List (List Nat)
  unit : String
  what : String
  role : Role := .norm
  /-- The value that this one refines or is a named exception of. -/
  refines : Option ValueId := none

def ValueId.get : ValueId → Value
  | .affordTopCompetitors => { q := .topCompetitorsChecked, scope := .any, rel := .exactly, forms := [[5]], unit := "", what := "top competitors by traffic checked for the same pattern" }
  | .affordStagedReleaseCycles => { q := .stagedReleaseCycles, scope := .any, rel := .atLeast, forms := [[1]], unit := "cycle", what := "release cycles a structural redesign ships with opt-in or revert path" }
  | .affordNonHoverDifferentiators => { q := .nonHoverDifferentiators, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "non-hover visual signals that set an interactive element apart" }
  | .affordStyleDimensionsDiffer => { q := .styleDimensionsDiffering, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "styling dimensions on which two control classes differ" }
  | .affordStyleDimensionsDifferTarget => { q := .styleDimensionsDiffering, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "styling dimensions on which every class pair of a better screen differs", role := .target, refines := some .affordStyleDimensionsDiffer }
  | .affordStateChannelsTarget => { q := .stateDistinguishingChannels, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "visual channels on which control states differ on a better screen", role := .target }
  | .affordPliancyStates => { q := .pliancyStates, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "distinguishable visual states of an imperative control" }
  | .affordHitAreaTouch => { q := .hitAreaSize, scope := .phone, rel := .atLeast, forms := [[44], [44, 44]], unit := "px", what := "hit area width and height of a target on a touch surface" }
  | .affordHitAreaPointer => { q := .hitAreaSize, scope := .any, rel := .atLeast, forms := [[32], [32, 32]], unit := "px", what := "hit area width and height of a dense control used with a pointer", refines := some .affordHitAreaTouch }
  | .affordHitAreaAbsolute => { q := .hitAreaSize, scope := .any, rel := .atLeast, forms := [[24]], unit := "px", what := "hit area under which no target is ever allowed", refines := some .affordHitAreaPointer }
  | .affordTargetGap => { q := .adjacentTargetGap, scope := .any, rel := .atLeast, forms := [[8]], unit := "px", what := "gap between adjacent interactive elements" }
  | .affordOppositeGap => { q := .oppositeIntentTargetGap, scope := .any, rel := .atLeast, forms := [[16]], unit := "px", what := "gap between a destructive action and a benign action", refines := some .affordTargetGap }
  | .affordEdgeMargin => { q := .globalControlEdgeMargin, scope := .any, rel := .exactly, forms := [[0]], unit := "px", what := "computed margin of a global desktop control on the side it touches" }
  | .affordEdgeSides => { q := .globalControlEdgeSides, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "sides of the screen a global desktop control touches" }
  | .affordMappingTwist => { q := .mappingTwistAngle, scope := .any, rel := .under, forms := [[90]], unit := "°", what := "twist between control layout and effect layout" }
  | .affordEffectsPerControl => { q := .unrelatedEffectsPerControl, scope := .any, rel := .atMost, forms := [[1]], unit := "", what := "unrelated effects driven by one control without a mode indicator" }
  | .affordUniversalIcons => { q := .universalIconSetSize, scope := .any, rel := .exactly, forms := [[5]], unit := "", what := "icons that need no label (home, search, back, close, menu)" }
  | .affordButtonHeights => { q := .buttonHeightScale, scope := .any, rel := .oneOf, forms := [[32, 40, 48]], unit := "px", what := "allowed button heights on one scale" }
  | .affordSecondaryActions => { q := .secondaryActionsPerView, scope := .any, rel := .atMost, forms := [[3]], unit := "", what := "secondary actions visible in one view" }
  | .affordPrimaryFills => { q := .solidPrimaryFillsPerView, scope := .any, rel := .exactly, forms := [[1]], unit := "", what := "solid high-contrast fills per view, dialog or popover" }
  | .affordClicksToHome => { q := .clicksToHome, scope := .any, rel := .exactly, forms := [[1]], unit := "click", what := "clicks from the deepest screen to a home or reset state" }
  | .affordWayfindingDepth => { q := .wayfindingDepthLevels, scope := .any, rel := .atLeast, forms := [[3]], unit := "levels", what := "navigation depth from which a clickable ancestor chain is required" }
  | .craftFirstImpressionMs => { q := .firstImpressionTime, scope := .any, rel := .about, forms := [[50]], unit := "ms", what := "time in which a visitor forms a first opinion of a site" }
  | .craftBeautyEaseCorrelation => { q := .beautyEaseCorrelation, scope := .any, rel := .atLeast, forms := [[0, 5]], unit := "", what := "correlation of perceived beauty with perceived ease of use" }
  | .craftSpacingSampleMin => { q := .sampledSpacingValueCount, scope := .any, rel := .atLeast, forms := [[10]], unit := "", what := "padding and margin values sampled in a spacing audit" }
  | .craftSpacingScale => { q := .spacingScale, scope := .any, rel := .oneOf, forms := [[4, 8, 16, 24]], unit := "px", what := "small repeated scale of padding and margin values" }
  | .craftAxesConsistent => { q := .personalityAxesConsistent, scope := .any, rel := .atLeast, forms := [[3, 4]], unit := "", what := "personality axes consistent, out of four" }
  | .craftGradientHueSpan => { q := .gradientHueSpan, scope := .page, rel := .atMost, forms := [[30]], unit := "°", what := "hue distance between the two stops of a gradient" }
  | .craftPropositionalDensity => { q := .propositionalDensity, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "deep propositions divided by surface propositions of a focal element" }
  | .craftMeaningsPerElement => { q := .meaningsPerElement, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "independently articulable meanings in one surface element" }
  | .craftIconUpscaleChunky => { q := .iconUpscaleFactor, scope := .any, rel := .between, forms := [[2, 4]], unit := "×", what := "scale factors at which small icons go chunky" }
  | .craftIconUpscaleMax => { q := .iconUpscaleFactor, scope := .any, rel := .under, forms := [[2]], unit := "×", what := "rendered size of an icon against its source design size", refines := some .craftIconUpscaleChunky }
  | .craftScreenshotTextMin => { q := .screenshotTextSize, scope := .any, rel := .atLeast, forms := [[8]], unit := "px", what := "smallest embedded text in a scaled screenshot" }
  | .craftExtractedMovesMin => { q := .extractedMovesPerReference, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "named moves extracted per logged reference" }
  | .craftIconStrokeRegular => { q := .iconStrokeBesideRegularText, scope := .any, rel := .exactly, forms := [[1, 5]], unit := "px", what := "icon stroke weight beside regular text" }
  | .craftIconStrokeMedium => { q := .iconStrokeBesideMediumText, scope := .any, rel := .exactly, forms := [[2]], unit := "px", what := "icon stroke weight beside medium text" }
  | .colorRelatedSetMin => { q := .relatedPaletteColors, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "related palette colours in a set the rule applies to" }
  | .colorGreyShades => { q := .greyShadeCount, scope := .any, rel := .between, forms := [[8, 10]], unit := "", what := "distinct grey shades in a full colour system" }
  | .colorGreyShadesPass => { q := .greyShadeCount, scope := .any, rel := .atLeast, forms := [[5]], unit := "", what := "distinct grey shades at the pass line of the ladder", refines := some .colorGreyShades }
  | .colorPrimaryHueCount => { q := .primaryHueCount, scope := .any, rel := .between, forms := [[1, 2]], unit := "", what := "primary hues in a colour system" }
  | .colorPrimaryShades => { q := .shadesPerHueScale, scope := .any, rel := .between, forms := [[5, 10]], unit := "", what := "shades in the scale of one primary hue" }
  | .colorSemanticShades => { q := .shadesPerSemanticScale, scope := .any, rel := .between, forms := [[5, 10]], unit := "", what := "shades in the scale of one semantic family" }
  | .colorAccentMax => { q := .accentColorsPerScreen, scope := .any, rel := .atMost, forms := [[3]], unit := "", what := "saturated accent colours doing emphasis work on one screen" }
  | .colorAccentTarget => { q := .accentColorsPerScreen, scope := .any, rel := .between, forms := [[1, 2]], unit := "", what := "accent colours on a better screen", role := .target, refines := some .colorAccentMax }
  | .colorNeutralShareApp => { q := .neutralAreaShare, scope := .appScreen, rel := .between, forms := [[70, 95]], unit := "%", what := "share of an app screen that stays neutral, by area" }
  | .colorLightnessMid => { q := .lightnessMidpoint, scope := .any, rel := .exactly, forms := [[50]], unit := "%", what := "lightness from which saturation is raised" }
  | .colorHueRotationRule => { q := .hueRotationDegrees, scope := .any, rel := .atMost, forms := [[20, 30]], unit := "°", what := "hue rotation to lighten or darken a shade (rule)" }
  | .colorHueRotationMax => { q := .hueRotationDegrees, scope := .any, rel := .atMost, forms := [[30]], unit := "°", what := "largest hue change between base and variant (test)", refines := some .colorHueRotationRule }
  | .colorShadeScaleTest => { q := .shadeScaleStepsPlotted, scope := .any, rel := .between, forms := [[5, 9]], unit := "", what := "steps of the shade scale plotted in the saturation test" }
  | .colorGreySatNever => { q := .greySaturation, scope := .any, rel := .never, forms := [[0]], unit := "%", what := "grey saturation that is not allowed" }
  | .colorGreySatBand => { q := .greySaturationBand, scope := .any, rel := .between, forms := [[12, 21]], unit := "%", what := "saturation band of a tinted grey scale" }
  | .colorGreyHueCool => { q := .greyHueCool, scope := .any, rel := .about, forms := [[208]], unit := "°", what := "hue of a cool grey scale" }
  | .colorGreyHueWarm => { q := .greyHueWarm, scope := .any, rel := .about, forms := [[40]], unit := "°", what := "hue of a warm grey scale" }
  | .colorInkNever => { q := .inkColor, scope := .any, rel := .never, forms := [[0]], unit := "", what := "ink colour that is never used" }
  | .colorTextOpacityMin => { q := .readTextOpacity, scope := .any, rel := .atLeast, forms := [[60]], unit := "%", what := "opacity floor of text that is read" }
  | .colorTextContrastNormal => { q := .textContrastNormal, scope := .any, rel := .atLeast, forms := [[4, 5, 1]], unit := ":1", what := "contrast ratio of normal text on its background" }
  | .colorTextContrastLarge => { q := .textContrastLarge, scope := .any, rel := .atLeast, forms := [[3, 1]], unit := ":1", what := "contrast ratio of large or bold text on its background" }
  | .colorNormalTextPx => { q := .largeTextThresholdPx, scope := .any, rel := .under, forms := [[18]], unit := "px", what := "text size below which text is normal" }
  | .colorLargeTextPt => { q := .largeTextSizePt, scope := .any, rel := .atLeast, forms := [[18]], unit := "pt", what := "size from which text is large" }
  | .colorBoldTextPt => { q := .boldLargeTextSizePt, scope := .any, rel := .atLeast, forms := [[14]], unit := "pt", what := "size from which bold text is large" }
  | .colorTextContrastNormalAAA => { q := .textContrastNormalAAA, scope := .any, rel := .atLeast, forms := [[7, 1]], unit := ":1", what := "AAA contrast ratio of normal text" }
  | .colorTextContrastLargeAAA => { q := .textContrastLargeAAA, scope := .any, rel := .atLeast, forms := [[4, 5, 1]], unit := ":1", what := "AAA contrast ratio of large text" }
  | .colorReadingContrast => { q := .readingContrastPercent, scope := .any, rel := .atLeast, forms := [[70]], unit := "%", what := "contrast share on reading-heavy surfaces" }
  | .colorBrightHueAngles => { q := .brightnessMaxHueAngles, scope := .any, rel := .oneOf, forms := [[60, 180, 300]], unit := "°", what := "hue angles of the perceived-brightness maxima" }
  | .colorNonTextContrast => { q := .nonTextContrast, scope := .any, rel := .atLeast, forms := [[3, 1]], unit := ":1", what := "contrast ratio of meaning-carrying marks against their ground" }
  | .colorSeriesMin => { q := .categoricalSeriesThreshold, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "categorical series from which a chart needs a second channel" }
  | .colorChannelsFail => { q := .redundantEncodingChannels, scope := .any, rel := .exactly, forms := [[1]], unit := "", what := "channels per series when colour alone carries it", refines := some .dataSingleChannelFails }
  | .colorChannelsMin => { q := .redundantEncodingChannels, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "independent channels per series", refines := some .dataRedundantChannelsMin }
  | .colorMergedFail => { q := .mergedSeriesFail, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "merged series or segments under simulation that fail the encoding" }
  | .colorStatusHueGap => { q := .statusAccentHueGap, scope := .any, rel := .atLeast, forms := [[15]], unit := "°", what := "hue gap between a status colour and the accent" }
  | .colorHuesDimRule => { q := .huesPerCategoricalDimension, scope := .any, rel := .atMost, forms := [[6, 7]], unit := "", what := "hues for one categorical dimension before grouping degrades" }
  | .colorHuesDimMax => { q := .huesPerCategoricalDimension, scope := .any, rel := .atMost, forms := [[7]], unit := "", what := "hues for one categorical dimension at the pass line", refines := some .colorHuesDimRule }
  | .colorHuesDimTarget => { q := .huesPerCategoricalDimension, scope := .any, rel := .atMost, forms := [[6]], unit := "", what := "hues for one categorical dimension on a better screen", role := .target, refines := some .colorHuesDimMax }
  | .colorDefaultHueBand => { q := .defaultMainHueBand, scope := .any, rel := .between, forms := [[235, 280]], unit := "°", what := "indigo to violet band of the default main colour" }
  | .copyInstructionSentencesMax => { q := .instructionSentences, scope := .any, rel := .atMost, forms := [[1]], unit := "sentences", what := "sentences in a surviving instruction" }
  | .copyAuditWordReduction => { q := .instructionWordReduction, scope := .any, rel := .atLeast, forms := [[50]], unit := "%", what := "word-count cut on instructional blocks in a first audit pass" }
  | .copySentenceLabels => { q := .sentenceShapedLabels, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "labels that read as a sentence" }
  | .copyRemovableSentences => { q := .removableSentences, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "sentences removable by the deletion test" }
  | .copyMaxCutRecovery => { q := .maximalCutRecovery, scope := .any, rel := .atMost, forms := [[20]], unit := "%", what := "further words recovered by a maximal-cut attempt" }
  | .copyUnechoedSecondaryFacts => { q := .unechoedSecondaryFacts, scope := .any, rel := .atMost, forms := [[1]], unit := "", what := "secondary task facts with no heading, bold or link echo" }
  | .copySpokenLabels => { q := .spokenStyleLabels, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "labels and headings in a spoken style the voice did not choose" }
  | .copyInternalLeaks => { q := .internalConceptLeaks, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "internal-concept leaks outside debug surfaces" }
  | .copyRegisterSwings => { q := .registerSwings, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "register swings across sampled screens" }
  | .copySampledScreens => { q := .sampledScreens, scope := .any, rel := .atLeast, forms := [[3]], unit := "screens", what := "screens sampled for register consistency" }
  | .copyFaultTokens => { q := .faultAttributingTokens, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "fault-attributing tokens in an error or alert" }
  | .copyTaglineWords => { q := .taglineWords, scope := .any, rel := .between, forms := [[6, 8]], unit := "words", what := "words in an identity tagline" }
  | .copyTaglineWordsOuter => { q := .taglineWords, scope := .any, rel := .between, forms := [[4, 12]], unit := "words", what := "tagline word band outside which a written justification is needed", refines := some .copyTaglineWords }
  | .copySalesWords => { q := .salesWords, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "listed sales words in visible text" }
  | .copySetPhrases => { q := .setPhrases, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "set phrases in visible text" }
  | .copyLongDashes => { q := .longDashes, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "long dashes between words in visible text" }
  | .xconTreatmentsPerRole => { q := .treatmentsPerRole, scope := .any, rel := .atMost, forms := [[1]], unit := "", what := "treatments allowed for one role" }
  | .xconDeviationCount => { q := .roleDeviationCount, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "deviations counted in a consistent system" }
  | .xconVisualWords => { q := .recurringVisualWords, scope := .any, rel := .between, forms := [[3, 5]], unit := "", what := "recurring visual words a reviewer names" }
  | .xconScreensShown => { q := .screensShownToReviewer, scope := .any, rel := .exactly, forms := [[3]], unit := "", what := "unrelated screens shown to the reviewer" }
  | .xconPredictedScreen => { q := .predictedScreenOrdinal, scope := .any, rel := .exactly, forms := [[4]], unit := "", what := "ordinal of the screen the reviewer predicts" }
  | .xconSampleValues => { q := .sampledSpacingValueCount, scope := .any, rel := .atLeast, forms := [[10]], unit := "", what := "padding or margin values sampled per screen" }
  | .xconStepDiffUnder => { q := .adjacentStepMin, scope := .any, rel := .under, forms := [[25]], unit := "%", what := "adjacent scale steps differing by less than this are a fail", refines := some .typoStepMin }
  | .xconBlockEdges => { q := .gridEdgeXValues, scope := .any, rel := .atMost, forms := [[4, 6]], unit := "", what := "distinct major-block edge x-values on a page" }
  | .xconNearMiss => { q := .nearMissProperties, scope := .any, rel := .between, forms := [[1, 2]], unit := "", what := "near-miss properties that make the uncanny zone" }
  | .xconTokenMatch => { q := .tokenMatchPct, scope := .any, rel := .exactly, forms := [[100]], unit := "%", what := "token match of a new component against the system" }
  | .xconLabelOverlapMin => { q := .navLabelTokenOverlapPct, scope := .any, rel := .atLeast, forms := [[70]], unit := "%", what := "token overlap of nav label and destination title" }
  | .xconUtilityItems => { q := .persistentUtilityCount, scope := .any, rel := .atMost, forms := [[5]], unit := "", what := "persistent utility items in the global nav" }
  | .xconPagesSampled => { q := .navPagesSampled, scope := .any, rel := .atLeast, forms := [[5]], unit := "", what := "representative pages diffed for the nav" }
  | .xconFormatsPerDatum => { q := .formatsPerDatum, scope := .any, rel := .atMost, forms := [[1]], unit := "", what := "formats allowed for the same datum across surfaces" }
  | .xconSiblingScreens => { q := .siblingScreensInventoried, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "sibling screens whose inventory is extracted" }
  | .xconLabelOverlapFlag => { q := .navLabelTokenOverlapPct, scope := .any, rel := .under, forms := [[70]], unit := "%", what := "token overlap under which a nav label pair is flagged", refines := some .xconLabelOverlapMin }
  | .dataSearchOrder => { q := .outlierSearchOrder, scope := .any, rel := .exactly, forms := [[1]], unit := "", what := "search cost order of an outlier, constant time" }
  | .dataOutlierTableMinValues => { q := .outlierTableValues, scope := .any, rel := .atLeast, forms := [[20]], unit := "", what := "same-class values in a table where the test applies" }
  | .dataPreattentiveVariables => { q := .preattentiveVariables, scope := .any, rel := .exactly, forms := [[8]], unit := "", what := "preattentive variables that can encode a value" }
  | .dataExceptionalEncodingChannelsMin => { q := .exceptionalValueEncodingChannels, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "preattentive variables that encode an exceptional value" }
  | .dataLabelValueRunMax => { q := .equalWeightLabelValueFields, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "fields in equal-weight Label: Value form that fail" }
  | .dataHeadlineChannelsMin => { q := .headlineWinningChannels, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "channels on which the headline figure wins" }
  | .dataComparatorsMin => { q := .metricComparators, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "comparators carried by each displayed metric" }
  | .dataLegendRoundTripsMax => { q := .legendRoundTrips, scope := .any, rel := .atMost, forms := [[1]], unit := "", what := "legend round-trips to identify one series" }
  | .dataDirectLabelSeriesMax => { q := .seriesPerChart, scope := .any, rel := .atMost, forms := [[5, 6]], unit := "", what := "series per chart that need direct end-labels" }
  | .dataSortTableMinRows => { q := .sortableTableRows, scope := .any, rel := .atLeast, forms := [[10]], unit := "", what := "rows of a quantitative table that need a sort control" }
  | .dataFilterCriteriaCount => { q := .filterQualityCriteria, scope := .any, rel := .exactly, forms := [[4]], unit := "", what := "filter-quality criteria in the list" }
  | .dataFilterCriteriaMet => { q := .filterCriteriaMet, scope := .any, rel := .exactly, forms := [[4, 4], [4]], unit := "", what := "filter-quality criteria a full pass meets" }
  | .dataFilterCriteriaThreshold => { q := .filterCriteriaMet, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "filter-quality criteria met at the threshold rung", refines := some .dataFilterCriteriaMet }
  | .dataFilterCombinedConditionsMin => { q := .filterCombinedConditions, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "conditions combined in one filter" }
  | .dataRedundantChannelsMin => { q := .redundantEncodingChannels, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "independent channels that encode a critical distinction" }
  | .dataSingleChannelFails => { q := .redundantEncodingChannels, scope := .any, rel := .never, forms := [[1]], unit := "", what := "channel count of a color-only encoding that fails", refines := some .dataRedundantChannelsMin }
  | .dataCategoricalSeriesMin => { q := .categoricalSeriesThreshold, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "categorical series from which a chart needs two channels" }
  | .dataPieMaxParts => { q := .pieParts, scope := .any, rel := .atMost, forms := [[5]], unit := "", what := "parts of a pie or donut chart" }
  | .dataSeriesSplitLimit => { q := .seriesPerChart, scope := .any, rel := .atMost, forms := [[5, 6]], unit := "", what := "lines per chart before it is split into small multiples" }
  | .densRareUseFrequency => { q := .rareControlUseFrequency, scope := .any, rel := .under, forms := [[1, 10]], unit := "", what := "controls used in fewer than 1 of 10 sessions" }
  | .densInitialOptionsMax => { q := .initialEqualWeightOptions, scope := .any, rel := .atMost, forms := [[8]], unit := "", what := "equally weighted options on a first render" }
  | .densLaterStepStart => { q := .laterStepStart, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "first step number that counts as a later step" }
  | .densLaterStepControlsTarget => { q := .laterStepControlsEarly, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "later-step controls shown before that step is reached" }
  | .densMoreRevealGroupsMin => { q := .revealedFieldGroups, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "field groups added in place by a More control" }
  | .densLeakedLaterStepControlsMax => { q := .laterStepControlsEarly, scope := .any, rel := .atMost, forms := [[2]], unit := "", what := "later-step controls tolerated on a first screen", refines := some .densLaterStepControlsTarget }
  | .densRareControlsFullWeightMax => { q := .rareControlsAtFullWeight, scope := .any, rel := .atMost, forms := [[1]], unit := "", what := "rare controls tolerated at full visual weight" }
  | .densTrimCountNever => { q := .visibleListTrimCount, scope := .any, rel := .never, forms := [[7]], unit := "", what := "item count a visible list is trimmed to by habit" }
  | .densDenseParentSiblingsMin => { q := .groupCueItemCount, scope := .any, rel := .atLeast, forms := [[5]], unit := "", what := "sibling items that make a parent need a grouping cue" }
  | .densGroupGapRatioMin => { q := .groupGapRatio, scope := .any, rel := .atLeast, forms := [[1, 5]], unit := "×", what := "group gap divided by within-group gap", refines := some .gestGroupGapRatioPass }
  | .densGroupingCuesMin => { q := .groupingCuesPerParent, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "visible grouping cues on a dense parent" }
  | .densMemoryChunkCount => { q := .memoryChunkCount, scope := .any, rel := .between, forms := [[3, 5]], unit := "", what := "groups a memory-bearing string is split into" }
  | .densMemoryChunkSize => { q := .memoryChunkSize, scope := .any, rel := .between, forms := [[3, 5]], unit := "", what := "characters or digits in each memory chunk" }
  | .densMemoryChunkSpan => { q := .memoryChunkSpan, scope := .any, rel := .about, forms := [[4, 1]], unit := "", what := "chunk capacity of short-term memory, four plus or minus one" }
  | .densRemovableTarget => { q := .removableElementsPerScreen, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "elements removable with zero loss, target per screen" }
  | .densRemovableMax => { q := .removableElementsPerScreen, scope := .any, rel := .atMost, forms := [[1]], unit := "", what := "removable elements tolerated at the pass line", refines := some .densRemovableTarget }
  | .densNoiseCategoriesPass => { q := .noiseCategoriesPresent, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "named noise categories that force a noise-reduction pass" }
  | .densNoiseCategoriesMax => { q := .noiseCategoriesPresent, scope := .any, rel := .atMost, forms := [[1]], unit := "", what := "named noise categories tolerated at the pass line", refines := some .densNoiseCategoriesPass }
  | .densFlaggedPairsTarget => { q := .nearlyTouchingTargetCount, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "adjacent control pairs that nearly touch, target" }
  | .densPdRedesignMax => { q := .propositionalDensity, scope := .any, rel := .atMost, forms := [[1]], unit := "", what := "propositional density at or below which a focal element is redone", refines := some .craftPropositionalDensity }
  | .densGlanceSecondsMax => { q := .glanceAnswerTime, scope := .any, rel := .atMost, forms := [[2]], unit := "s", what := "seconds to read status from the screen alone" }
  | .densCompetingCtasMin => { q := .competingNearEqualElements, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "near-equal competing CTAs that mark a degraded surface" }
  | .densCompetingMax => { q := .competingNearEqualElements, scope := .any, rel := .atMost, forms := [[2]], unit := "", what := "near-equal competing elements tolerated at the pass line", refines := some .densCompetingCtasMin }
  | .densAccretionPeriodsMin => { q := .accretionTimePeriods, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "time periods of additions that signal governance drift" }
  | .densAccretionOwnersMin => { q := .accretionOwners, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "owners of additions that signal governance drift" }
  | .densAvoidableExciseTarget => { q := .avoidableExciseCount, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "avoidable excise elements or steps, target" }
  | .densInternalLeaksTarget => { q := .internalConceptLeaks, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "internal-concept leaks in user copy outside debug surfaces" }
  | .densFrequentTapsMax => { q := .frequentActionTaps, scope := .phone, rel := .atMost, forms := [[1]], unit := "tap", what := "taps from the default view to a frequent control" }
  | .densRareTapsMin => { q := .rareActionTaps, scope := .phone, rel := .atLeast, forms := [[2]], unit := "taps", what := "taps deep at which a rare control may sit" }
  | .densAuditedTopTasks => { q := .auditedTopTasks, scope := .any, rel := .between, forms := [[1, 3]], unit := "", what := "top tasks whose taps-to-complete are audited" }
  | .depthCuesPerControl => { q := .depthCuesPerControl, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "depth cues on every pressable control" }
  | .depthShadowScaleSteps => { q := .shadowScaleSteps, scope := .any, rel := .between, forms := [[4, 5]], unit := "", what := "steps in the fixed shadow scale" }
  | .depthShadowStepsMin => { q := .shadowScaleSteps, scope := .any, rel := .atLeast, forms := [[4]], unit := "", what := "distinct shadow steps with strictly increasing blur and offset", refines := some .depthShadowScaleSteps }
  | .depthSolidShadowBlur => { q := .solidShadowBlur, scope := .any, rel := .exactly, forms := [[0]], unit := "px", what := "blur radius of a flat design solid shadow" }
  | .depthCuesPerPanel => { q := .depthCuesPerPanel, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "depth cues on every panel or card" }
  | .depthDistinguishingDimensions => { q := .styleDimensionsDiffering, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "styling dimensions that set a control class apart from every other" }
  | .dialogModalTasksPerSession => { q := .frequentTasksRequiringModal, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "frequent tasks that need a modal" }
  | .dialogTerminatingButtons => { q := .modalTerminatingButtons, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "bottom terminating pushbuttons in a modal" }
  | .dialogPrimaryActionsMax => { q := .primaryWeightActionsInPanel, scope := .any, rel := .atMost, forms := [[1]], unit := "", what := "solid primary-weight actions in an expanded panel" }
  | .dialogScrollDumpItems => { q := .unstructuredListItems, scope := .any, rel := .under, forms := [[50]], unit := "", what := "items of an unstructured scroll-dump in a panel" }
  | .dialogFeatureRichItems => { q := .featureRichMenuItems, scope := .any, rel := .atLeast, forms := [[6]], unit := "", what := "heterogeneous items that make a menu feature-rich" }
  | .dialogNestingDepth => { q := .modalNestingDepthNested, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "modal nesting depth that counts as nested" }
  | .dialogNestedModalCount => { q := .nestedModalOccurrences, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "nested modal occurrences on a traced path" }
  | .dialogAnchorVisible => { q := .anchorVisibleShare, scope := .any, rel := .atLeast, forms := [[80]], unit := "%", what := "share of the clicked anchor box that stays visible" }
  | .dialogPinnedIntersections => { q := .pinnedOverlayIntersections, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "pairwise intersections between pinned overlays" }
  | .dialogStepsWithoutExit => { q := .overlayStepsWithoutExit, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "overlay or wizard steps without cancel, back or close" }
  | .dialogCancelableOpSeconds => { q := .cancelableOperationDuration, scope := .any, rel := .atLeast, forms := [[2]], unit := "s", what := "operation length above which a Cancel is required" }
  | .dialogCancelEffectSeconds => { q := .cancelEffectDelay, scope := .any, rel := .atMost, forms := [[2]], unit := "s", what := "time for a Cancel to take visible effect" }
  | .dialogDeepStateLevels => { q := .wayfindingDepthLevels, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "levels of depth at which a state needs an ancestor chain" }
  | .dialogWayfindingOnDeep => { q := .wayfindingElementsOnDeepState, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "wayfinding elements on a deep state, where none is a fail" }
  | .emptyInstructionSentencesMax => { q := .instructionSentences, scope := .any, rel := .atMost, forms := [[1]], unit := "", what := "sentences of instruction text that may survive" }
  | .emptyGuidanceExamplesMin => { q := .guidanceExamples, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "guidance instances that include a working example", role := .target }
  | .emptyStoryElements => { q := .storyElements, scope := .any, rel := .exactly, forms := [[6]], unit := "", what := "story elements a guided flow carries" }
  | .emptyStoryElementsPass => { q := .storyElementsPresent, scope := .any, rel := .atLeast, forms := [[4]], unit := "", what := "story elements present to pass the audit" }
  | .errCatADialogsRemaining => { q := .errorDialogsAutoCorrectable, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "error dialogs on auto-correctable input remaining" }
  | .errFormatVariantsAccepted => { q := .formatVariantsAccepted, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "common variants each canonical-format field accepts" }
  | .errChecklistParts => { q := .errorDialogChecklistParts, scope := .any, rel := .exactly, forms := [[3]], unit := "", what := "parts of the error dialog copy checklist" }
  | .errChecklistPartsRung5 => { q := .errorDialogChecklistPartsMet, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "checklist parts present, as rung 5 states it" }
  | .errActionOptions => { q := .dialogActionableOptions, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "actionable options beyond a bare OK" }
  | .errConfirmRate => { q := .affirmativeClickRate, scope := .any, rel := .about, forms := [[90]], unit := "%", what := "affirmative click rate above which confirmation is removed" }
  | .errConfirmSteps => { q := .explicitConfirmationSteps, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "explicit confirmation steps for irreversible actions" }
  | .errUndoDepth => { q := .undoStackDepth, scope := .any, rel := .atLeast, forms := [[10, 12]], unit := "", what := "undo levels kept on an editing surface" }
  | .errBulkUndoEntries => { q := .bulkUndoEntries, scope := .any, rel := .exactly, forms := [[1]], unit := "", what := "undo entries a bulk gesture on N objects produces" }
  | .errLongOpSeconds => { q := .cancelableOperationDuration, scope := .any, rel := .atLeast, forms := [[2]], unit := "s", what := "operation length above which a cancel is required" }
  | .errCancelSeconds => { q := .cancelEffectDelay, scope := .any, rel := .atMost, forms := [[2]], unit := "s", what := "time within which a cancel takes effect" }
  | .errCriticalChannels => { q := .redundantEncodingChannels, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "independent channels carrying critical information", refines := some .dataRedundantChannelsMin }
  | .errStringExpansion => { q := .textExpansionFactor, scope := .any, rel := .exactly, forms := [[3]], unit := "×", what := "string expansion factor the layout must survive", refines := some .layTextExpansion }
  | .feedInstantUnder => { q := .instantLatency, scope := .any, rel := .under, forms := [[0, 1]], unit := "s", what := "latency below which feedback adds nothing" }
  | .feedInstantAtMost => { q := .instantLatency, scope := .any, rel := .atMost, forms := [[0, 1]], unit := "s", what := "latency bucket that needs nothing extra", refines := some .feedInstantUnder }
  | .feedSubtleCueAbout => { q := .subtleCueLatency, scope := .any, rel := .about, forms := [[1]], unit := "s", what := "latency up to which one subtle cue suffices" }
  | .feedSubtleCueAtMost => { q := .subtleCueLatency, scope := .any, rel := .atMost, forms := [[1]], unit := "s", what := "latency bucket that needs one subtle cue", refines := some .feedSubtleCueAbout }
  | .feedProgressRange => { q := .progressBarLatency, scope := .any, rel := .between, forms := [[1, 10]], unit := "s", what := "latency range that needs a visible progress indicator" }
  | .feedProgressAtMost => { q := .progressBarLatency, scope := .any, rel := .atMost, forms := [[10]], unit := "s", what := "latency bucket that needs a progress indicator", refines := some .feedProgressRange }
  | .feedLongWaitAbove => { q := .longWaitLatency, scope := .any, rel := .atLeast, forms := [[10]], unit := "s", what := "latency above which explicit status, estimate and cancel are required" }
  | .feedIndicatorAbove => { q := .indicatorRequiredLatency, scope := .any, rel := .atLeast, forms := [[1]], unit := "s", what := "latency above which an indicator is required" }
  | .feedAckLatencyMax => { q := .interactiveAckLatency, scope := .any, rel := .atMost, forms := [[400]], unit := "ms", what := "press to first visible response, upper bound" }
  | .feedResponseTypical => { q := .interactiveAckLatency, scope := .any, rel := .about, forms := [[400]], unit := "ms", what := "typical interactive response time before a skeleton is needed", refines := some .feedAckLatencyMax }
  | .feedAckPercentile => { q := .latencyPercentile, scope := .any, rel := .exactly, forms := [[95]], unit := "", what := "percentile at which the response time is measured" }
  | .feedTierCount => { q := .feedbackTierCount, scope := .any, rel := .exactly, forms := [[4]], unit := "", what := "number of feedback tiers by latency" }
  | .feedWaitAbout => { q := .waitIndicatorLatency, scope := .any, rel := .about, forms := [[2]], unit := "s", what := "wait length above which motion, stage and progress show" }
  | .feedWaitAbove => { q := .waitIndicatorLatency, scope := .any, rel := .atLeast, forms := [[2]], unit := "s", what := "wait length above which all three signals show at once", refines := some .feedWaitAbout }
  | .feedClsTest => { q := .layoutShift, scope := .any, rel := .about, forms := [[0]], unit := "", what := "layout shift while placeholders are replaced" }
  | .feedClsPass => { q := .layoutShift, scope := .any, rel := .oneOf, forms := [[0], [0, 0, 1]], unit := "", what := "layout shift of a passing loading state", refines := some .feedClsTest }
  | .feedBlankMax => { q := .blankInterval, scope := .any, rel := .about, forms := [[1]], unit := "s", what := "blank white interval that fails" }
  | .feedTransitionAbout => { q := .transitionDuration, scope := .any, rel := .about, forms := [[300]], unit := "ms", what := "duration class of a transition" }
  | .feedTransitionAtMost => { q := .transitionDuration, scope := .any, rel := .atMost, forms := [[300]], unit := "ms", what := "longest duration of a spatial transition", refines := some .feedTransitionAbout }
  | .feedRapidInputs => { q := .rapidInputCount, scope := .any, rel := .exactly, forms := [[10]], unit := "", what := "rapid repeated inputs that must coalesce into one animation" }
  | .feedFocusRingWidth => { q := .focusRingWidth, scope := .any, rel := .exactly, forms := [[2]], unit := "px", what := "focus ring width" }
  | .feedFocusRingMin => { q := .focusRingWidth, scope := .any, rel := .atLeast, forms := [[2]], unit := "px", what := "smallest focus ring width", refines := some .feedFocusRingWidth }
  | .feedFocusRingOffset => { q := .focusRingOffset, scope := .any, rel := .exactly, forms := [[2]], unit := "px", what := "gap between the control and its focus ring" }
  | .feedFieldRing => { q := .fieldFocusRingWidth, scope := .any, rel := .never, forms := [[3]], unit := "px", what := "soft ring around a focused field in place of the focus ring" }
  | .feedStateChannels => { q := .stateDistinguishingChannels, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "channels on which two states differ" }
  | .formRecallValuesTarget => { q := .recalledValues, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "values the user must recall from memory across a flow" }
  | .formEdgeStringsMin => { q := .edgeCaseStrings, scope := .any, rel := .atLeast, forms := [[5]], unit := "", what := "known-valid edge-case strings tried per constrained field" }
  | .formHintSizeGap => { q := .hintSizeGap, scope := .any, rel := .atLeast, forms := [[2]], unit := "pt", what := "hint font size below label font size" }
  | .formHintSizeGapNever => { q := .hintSizeGap, scope := .any, rel := .never, forms := [[1]], unit := "pt", what := "hint size gap that looks like a mistake", refines := some .formHintSizeGap }
  | .formRejectedSuggestions => { q := .rejectedSuggestions, scope := .any, rel := .about, forms := [[3]], unit := "", what := "times a suggestion is rejected before it stops appearing" }
  | .formTierPickerOptionsMax => { q := .tierPickerOptions, scope := .any, rel := .atMost, forms := [[5]], unit := "", what := "mutually-exclusive options in a tier or plan picker" }
  | .formRepeatedObjectsMin => { q := .repeatedObjects, scope := .any, rel := .atLeast, forms := [[5]], unit := "", what := "objects a sequence repeats on before a macro is due" }
  | .formLanguagesMin => { q := .shippedLanguages, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "languages shipped before a reorder plan is needed" }
  | .gestGroupGapRatioStrict => { q := .groupGapRatio, scope := .any, rel := .atLeast, forms := [[2, 1]], unit := ":1", what := "between-group gap to within-group gap, stricter floor", refines := some .gestGroupGapRatioPass }
  | .gestGroupGapRatioPass => { q := .groupGapRatio, scope := .any, rel := .atLeast, forms := [[1, 5, 1], [1, 5]], unit := ":1", what := "between-group gap to within-group gap, pass floor" }
  | .gestHueCountMax => { q := .huesPerCategoricalDimension, scope := .any, rel := .between, forms := [[6, 7]], unit := "", what := "hues encoding one category dimension, ceiling", refines := some .colorHuesDimRule }
  | .gestHueCountPass => { q := .huesPerCategoricalDimension, scope := .any, rel := .atMost, forms := [[7]], unit := "", what := "hues encoding one category dimension at pass line", refines := some .gestHueCountMax }
  | .gestHueCountTarget => { q := .huesPerCategoricalDimension, scope := .any, rel := .atMost, forms := [[6]], unit := "", what := "hues encoding one category dimension on a better screen", role := .target }
  | .gestChunkGroupMinItems => { q := .groupCueItemCount, scope := .any, rel := .atLeast, forms := [[5]], unit := "items", what := "related items from which a grouping cue is required" }
  | .gestGroupingCueCountMin => { q := .groupingCuesPerParent, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "grouping cues a large related group carries" }
  | .gestMemoryChunkCount => { q := .memoryChunkCount, scope := .any, rel := .between, forms := [[3, 5], [4, 1]], unit := "chunks", what := "chunks in a memory-bearing string", refines := some .densMemoryChunkCount }
  | .gestMemoryChunkSize => { q := .memoryChunkSize, scope := .any, rel := .between, forms := [[3, 5]], unit := "chars", what := "characters in one chunk of a memory-bearing string" }
  | .gestNavGroupingMinItems => { q := .navItemsNeedingGroups, scope := .any, rel := .atLeast, forms := [[8]], unit := "items", what := "nav or option items from which labeled groups are required" }
  | .gestNavMythCutCount => { q := .navItemCountMythFlag, scope := .any, rel := .exactly, forms := [[7]], unit := "items", what := "nav item count that flags a myth-driven cut" }
  | .gestOrientationPopoutMin => { q := .orientationDifference, scope := .any, rel := .atLeast, forms := [[30]], unit := "deg", what := "orientation difference that makes an element pop out" }
  | .gestRadialSpacingMin => { q := .radialReferenceSpacing, scope := .any, rel := .atLeast, forms := [[30]], unit := "deg", what := "angular spacing between radial reference marks" }
  | .gestRadialTickIncrement => { q := .radialTickIncrement, scope := .any, rel := .exactly, forms := [[30]], unit := "deg", what := "angular increment of added tick marks" }
  | .hierVisualRankDefectMin => { q := .visualRankOfTopImportanceDefect, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "visual rank at which an importance-1 element is a defect" }
  | .hierEqualTreatmentCollisionsTarget => { q := .equalTreatmentCollisions, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "unequal elements sharing one weight, size and colour" }
  | .hierIdenticalDataPointsFail => { q := .identicalTreatmentDataPoints, scope := .any, rel := .atLeast, forms := [[5]], unit := "", what := "distinct data points at identical treatment that fail" }
  | .hierSizeRatioLeverMin => { q := .sizeRatioBetweenImportanceTiers, scope := .any, rel := .atLeast, forms := [[1, 5]], unit := "x", what := "size ratio that lets two elements read as different importance" }
  | .hierEqualLeversMin => { q := .leversDifferingPerUnequalPair, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "levers on which an unequal pair must differ" }
  | .hierSecondaryElementsCount => { q := .secondaryElementsPerScreen, scope := .any, rel := .between, forms := [[2, 3]], unit := "", what := "secondary elements on a screen with one peak" }
  | .hierFontSizeRatioFlag => { q := .fontSizeRatioOnComponent, scope := .any, rel := .atMost, forms := [[2, 1, 1]], unit := ":1", what := "largest to smallest font size on one component" }
  | .hierFontSizeRatioCompressed => { q := .fontSizeRatioOnComponent, scope := .any, rel := .between, forms := [[1, 3, 1, 5, 1]], unit := ":1", what := "size ratio when weight and colour carry the hierarchy", refines := some .hierFontSizeRatioFlag }
  | .hierFontWeightsMax => { q := .fontWeightCountOnComponent, scope := .any, rel := .atMost, forms := [[2]], unit := "", what := "font weights on one component" }
  | .hierGreyShadesMax => { q := .greyShadeCountOnComponent, scope := .any, rel := .atMost, forms := [[2]], unit := "", what := "grey text shades on one component" }
  | .hierFontWeightsLeverMin => { q := .fontWeightCountForLever, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "font weights that count as a non-size lever" }
  | .hierGreyShadesLeverMin => { q := .greyShadeCountForLever, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "text greys that count as a non-size lever" }
  | .hierFontWeightsPairTarget => { q := .fontWeights, scope := .appScreen, rel := .oneOf, forms := [[400, 500, 600]], unit := "", what := "font weights of the four-level text system on an app screen", role := .target, refines := some .typoFontWeightsApp }
  | .hierContrastGapSiblingsFlag => { q := .contrastGapActiveVsInactive, scope := .any, rel := .atMost, forms := [[1, 0]], unit := "", what := "contrast gap between active item and siblings that fails" }
  | .hierLabelValueFieldsMin => { q := .equalWeightLabelValueFields, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "Label: Value fields on one card that need a fix" }
  | .hierUnresolvedLabelPairsTarget => { q := .unresolvedLabelValuePairs, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "unresolved equal-weight Label: Value pairs" }
  | .hierBorderWiden => { q := .borderWidthFix, scope := .any, rel := .exactly, forms := [[1, 2]], unit := "px", what := "border width change that strengthens a faint border" }
  | .hierBorderLightnessStepMax => { q := .borderLightnessStep, scope := .any, rel := .atMost, forms := [[10]], unit := "points", what := "HSL lightness points a border may darken in one step" }
  | .hierChannelsDifferMin => { q := .differingVisualChannelsConfirmButtons, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "visual channels on which confirm buttons differ" }
  | .hierLongListItemsMin => { q := .listItemsForPositionRule, scope := .any, rel := .atLeast, forms := [[7]], unit := "", what := "list items from which the position rule applies" }
  | .hierConsequentialItemPosition => { q := .consequentialItemPosition, scope := .any, rel := .exactly, forms := [[1]], unit := "", what := "list position of the most consequential item besides last" }
  | .hierBuriedPositions => { q := .buriedItemPositionRange, scope := .any, rel := .never, forms := [[3, 2]], unit := "", what := "mid-list positions where the consequential item is buried" }
  | .hierTopEmphasisElementsMax => { q := .topEmphasisElementsPerScreen, scope := .any, rel := .atMost, forms := [[2]], unit := "", what := "unrelated elements at the same top emphasis level" }
  | .hierEmphasisShareDilutionBand => { q := .emphasizedElementShare, scope := .any, rel := .between, forms := [[15, 20]], unit := "%", what := "emphasized share of visible elements that cancels itself" }
  | .hierEmphasisShareMax => { q := .emphasizedElementShare, scope := .any, rel := .atMost, forms := [[20]], unit := "%", what := "emphasized share of visible elements at the pass line", refines := some .hierEmphasisShareDilutionBand }
  | .hierEmphasisShareKrugMax => { q := .emphasizedElementShare, scope := .any, rel := .atMost, forms := [[30]], unit := "%", what := "share of elements with emphasis that signals over-formatting", refines := some .hierEmphasisShareDilutionBand }
  | .hierPeerOptionsMin => { q := .peerOptionsInSet, scope := .any, rel := .atLeast, forms := [[10]], unit := "", what := "peer options from which a priority marker is needed" }
  | .hierPriorityMarkersMin => { q := .priorityMarkersInSet, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "visible priority markers in a set of peer options" }
  | .hierFocalPointsOutsidePathMax => { q := .focalPointsOutsideReadingPath, scope := .any, rel := .atMost, forms := [[3]], unit := "", what := "strong focal points outside the intended reading path" }
  | .layRegionWeightRatioMax => { q := .regionWeightRatio, scope := .any, rel := .atMost, forms := [[2]], unit := "×", what := "weight ratio between two similar-sized regions, above which it fails" }
  | .layFocalPointsMax => { q := .focalPointsOutsideReadingPath, scope := .any, rel := .atMost, forms := [[3]], unit := "", what := "strong high-contrast focal points outside the reading path" }
  | .layThirdsIntersections => { q := .thirdsIntersections, scope := .any, rel := .exactly, forms := [[4]], unit := "", what := "intersections of the rule-of-thirds grid" }
  | .layNaturalWidth => { q := .componentNaturalWidth, scope := .any, rel := .between, forms := [[400, 600]], unit := "px", what := "natural width of a component" }
  | .layStretchViewport => { q := .viewportWidthStretch, scope := .any, rel := .atLeast, forms := [[1400]], unit := "px", what := "viewport width past which a component counts as stretched" }
  | .layLineLength => { q := .lineLength, scope := .any, rel := .between, forms := [[45, 75]], unit := "ch", what := "characters per line of running text" }
  | .layGridEdgeValues => { q := .gridEdgeXValues, scope := .any, rel := .atMost, forms := [[4, 6]], unit := "", what := "distinct edge x-values across a gridded page" }
  | .layHeadlineRatioDesktop => { q := .headlineBodyRatio, scope := .any, rel := .about, forms := [[2, 5]], unit := "×", what := "headline to body size ratio at desktop" }
  | .layHeadlineRatioMobile => { q := .headlineBodyRatio, scope := .any, rel := .between, forms := [[1, 5, 1, 7]], unit := "×", what := "headline to body size ratio at mobile", refines := some .layHeadlineRatioDesktop }
  | .layHeadlineRatioMobilePass => { q := .headlineBodyRatio, scope := .any, rel := .about, forms := [[2]], unit := "×", what := "mobile ratio the pass rung accepts after shrinking", refines := some .layHeadlineRatioMobile }
  | .layPercentileBand => { q := .testPercentileBand, scope := .any, rel := .between, forms := [[1, 99]], unit := "percentile", what := "percentile band that layouts and fixtures must cover" }
  | .layTextExpansion => { q := .textExpansionFactor, scope := .any, rel := .atLeast, forms := [[3]], unit := "×", what := "text length growth the layout must survive" }
  | .layFigureGroundCues => { q := .figureGroundCues, scope := .any, rel := .exactly, forms := [[4]], unit := "", what := "figure-ground cues in the list" }
  | .layFigureGroundCuesMin => { q := .figureGroundCuesSatisfied, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "figure-ground cues the focal element must satisfy" }
  | .layLateControlsMax => { q := .laterStepControlsEarly, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "controls on the first screen that belong to a late step", refines := some .densLaterStepControlsTarget }
  | .layLateStepFrom => { q := .laterStepStart, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "first task step counted as a late step" }
  | .layPeerCardGridMin => { q := .peerCardGroupSize, scope := .any, rel := .atLeast, forms := [[3]], unit := "", what := "same-size cards in a group that the rule applies to" }
  | .navLocateSeconds => { q := .trunkItemLocateSeconds, scope := .any, rel := .atMost, forms := [[2]], unit := "s", what := "time to locate each trunk-test item on a blurred view" }
  | .navHeroNamingSeconds => { q := .heroNamingSeconds, scope := .any, rel := .atMost, forms := [[5]], unit := "s", what := "time for a cold viewer to name what the product does" }
  | .navWayfindingDepth => { q := .wayfindingDepthLevels, scope := .any, rel := .atLeast, forms := [[3]], unit := "levels", what := "navigation depth from which a screen needs a wayfinding element" }
  | .navWayfindingDepthApp => { q := .wayfindingDepthLevels, scope := .appScreen, rel := .atLeast, forms := [[3]], unit := "levels", what := "navigation depth from which an app needs breadcrumbs", refines := some .navWayfindingDepth }
  | .navWayfindingMin => { q := .wayfindingElementCount, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "wayfinding elements a deep screen must carry" }
  | .navAppTopItems => { q := .topLevelNavItems, scope := .appScreen, rel := .atMost, forms := [[5]], unit := "", what := "top-level navigation items in an app" }
  | .navSideBarMinWidth => { q := .sideBarMinWidth, scope := .appScreen, rel := .atLeast, forms := [[1024]], unit := "px", what := "viewport width from which a side bar is allowed" }
  | .navTopCategories => { q := .topLevelCategoriesVisible, scope := .any, rel := .atMost, forms := [[7]], unit := "", what := "top-level categories visible by default" }
  | .navGroupCueItems => { q := .groupCueItemCount, scope := .any, rel := .atLeast, forms := [[5]], unit := "", what := "related items in a group that need a visible grouping cue" }
  | .navGroupSpacingRatio => { q := .groupGapRatio, scope := .any, rel := .atLeast, forms := [[1, 5]], unit := "×", what := "inter-group spacing relative to within-group spacing", refines := some .gestGroupGapRatioPass }
  | .navFacetSetSize => { q := .facetOptionSetSize, scope := .any, rel := .atLeast, forms := [[15]], unit := "", what := "option set size that needs a structuring facet" }
  | .navUtilityCount => { q := .persistentUtilityCount, scope := .any, rel := .atMost, forms := [[5]], unit := "", what := "persistent utility items in the navigation" }
  | .navDiffPageSample => { q := .navPagesSampled, scope := .any, rel := .atLeast, forms := [[5]], unit := "pages", what := "pages sampled to diff the navigation" }
  | .navLocationChannels => { q := .locationIndicatorChannels, scope := .any, rel := .atLeast, forms := [[2]], unit := "", what := "independent visual channels that mark the current location" }
  | .navNameMatchOverlap => { q := .navLabelTokenOverlapPct, scope := .any, rel := .atLeast, forms := [[70]], unit := "%", what := "token overlap between a clicked label and the destination heading", refines := some .xconLabelOverlapMin }
  | .navReferenceLevel => { q := .navReferenceLevel, scope := .any, rel := .exactly, forms := [[1]], unit := "", what := "the navigation level whose visual system lower levels keep" }
  | .navLowerLevels => { q := .navLowerLevelsKeepingSystem, scope := .any, rel := .atLeast, forms := [[2, 3]], unit := "", what := "navigation levels that must keep the level-1 system" }
  | .navCompareLevel => { q := .navComparedDeepLevel, scope := .any, rel := .exactly, forms := [[3]], unit := "", what := "the deep level compared against level 1" }
  | .navFlowMinSteps => { q := .progressMapFlowSteps, scope := .any, rel := .atLeast, forms := [[3]], unit := "steps", what := "steps of a linear flow from which a progress map is required" }
  | .methReviewPercentileBounds => { q := .testPercentileBand, scope := .any, rel := .between, forms := [[1, 99]], unit := "percentile", what := "percentile content extremes a review must include" }
  | .methReviewFixtureItemsMin => { q := .reviewFixtureItemCount, scope := .any, rel := .exactly, forms := [[0]], unit := "items", what := "item count of the empty-state fixture in a review" }
  | .spacePaddingProbe => { q := .paddingReductionProbe, scope := .any, rel := .between, forms := [[20, 30]], unit := "%", what := "padding reduction used to test generous spacing" }
  | .spaceBandSpacious => { q := .spaciousSpacingBand, scope := .any, rel := .between, forms := [[24, 96]], unit := "px", what := "spacing range of a spacious screen" }
  | .spaceBandStandard => { q := .standardSpacingBand, scope := .any, rel := .between, forms := [[16, 64]], unit := "px", what := "spacing range of a standard screen" }
  | .spaceBandDense => { q := .denseSpacingBand, scope := .any, rel := .between, forms := [[8, 32]], unit := "px", what := "spacing range of a dense screen" }
  | .spaceSampledContainers => { q := .sampledContainerCount, scope := .any, rel := .exactly, forms := [[3]], unit := "", what := "containers sampled for the doubling test" }
  | .spaceStepGrowth => { q := .scaleStepGrowth, scope := .any, rel := .atLeast, forms := [[25]], unit := "%", what := "growth between adjacent spacing scale steps" }
  | .spaceSampledValues => { q := .sampledSpacingValueCount, scope := .any, rel := .atLeast, forms := [[10]], unit := "", what := "padding and margin values sampled in a screen audit" }
  | .spaceDistinctSet => { q := .distinctSpacingValueCount, scope := .any, rel := .atMost, forms := [[8]], unit := "", what := "distinct spacing values in the repeated set" }
  | .spaceNearDupTol => { q := .nearDuplicateTolerance, scope := .any, rel := .atMost, forms := [[20]], unit := "%", what := "closeness within which two values are near-duplicates" }
  | .spaceNearDupPairs => { q := .nearDuplicatePairCount, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "near-duplicate spacing value pairs" }
  | .spaceIconPadDelta => { q := .iconSidePaddingReduction, scope := .any, rel := .about, forms := [[2]], unit := "px", what := "padding taken off the icon side of a control" }
  | .spaceGroupRatio => { q := .groupGapRatio, scope := .any, rel := .about, forms := [[2, 1]], unit := ":1", what := "between-group gap compared with within-group gap", refines := some .gestGroupGapRatioStrict }
  | .spaceTouchFloor => { q := .hitAreaSize, scope := .any, rel := .atLeast, forms := [[44]], unit := "px", what := "minimum width and height of an interactive target", refines := some .affordHitAreaTouch }
  | .spacePointerFloor => { q := .hitAreaSize, scope := .any, rel := .atLeast, forms := [[32]], unit := "px", what := "minimum target size on a desktop screen with a pointer", refines := some .spaceTouchFloor }
  | .spaceNeverUnder => { q := .hitAreaSize, scope := .any, rel := .atLeast, forms := [[24]], unit := "px", what := "absolute minimum target size on any screen", refines := some .spacePointerFloor }
  | .spaceAdjGap => { q := .adjacentTargetGap, scope := .any, rel := .atLeast, forms := [[8]], unit := "px", what := "gap between adjacent interactive targets" }
  | .spaceOppositeGap => { q := .oppositeIntentTargetGap, scope := .any, rel := .atLeast, forms := [[16]], unit := "px", what := "gap between opposite-intent targets such as accept and deny" }
  | .spaceNearTouching => { q := .nearlyTouchingTargetCount, scope := .any, rel := .exactly, forms := [[0]], unit := "", what := "controls that nearly touch or lack a gutter" }
  | .spaceBigTarget => { q := .primaryTargetSize, scope := .any, rel := .atLeast, forms := [[48]], unit := "px", what := "size of primary targets on a better screen", role := .target, refines := some .spaceTouchFloor }
  | .tableListDiffMinItems => { q := .listItemsNeedingDifferentiator, scope := .any, rel := .atLeast, forms := [[10]], unit := "items", what := "list length from which each row needs a visual differentiator" }
  | .tableDiffPerRowMin => { q := .differentiatorsPerRow, scope := .any, rel := .atLeast, forms := [[1]], unit := "", what := "visual differentiators per row of a qualifying list" }
  | .tableSortMinRows => { q := .sortableTableRows, scope := .any, rel := .atLeast, forms := [[10]], unit := "rows", what := "quantitative table length from which a sort control is required" }
  | .tablePositionMinItems => { q := .listItemsForPositionRule, scope := .any, rel := .atLeast, forms := [[7]], unit := "items", what := "list length from which the critical item position is checked" }
  | .tableCritEndPosition => { q := .consequentialItemPosition, scope := .any, rel := .exactly, forms := [[1]], unit := "", what := "position of the most consequential item at the start of a list" }
  | .tableMidPosFrom => { q := .criticalItemMidStart, scope := .any, rel := .never, forms := [[3]], unit := "", what := "first mid-list position where the critical item must not sit" }
  | .tableMidPosToOffset => { q := .criticalItemMidEndOffset, scope := .any, rel := .never, forms := [[2]], unit := "", what := "offset from the end that closes the dead-middle positions" }
  | .tableSelectedCuesMin => { q := .selectedItemCues, scope := .any, rel := .atLeast, forms := [[2]], unit := "cues", what := "independent visual cues that mark the selected item" }
  | .typoTypefaces => { q := .typefaceCount, scope := .any, rel := .atMost, forms := [[1, 2], [2]], unit := "", what := "typefaces on one screen" }
  | .typoSizeCountMax => { q := .sizeCount, scope := .any, rel := .atMost, forms := [[5, 6], [6]], unit := "", what := "distinct type sizes on a dense screen" }
  | .typoSizeCountApp => { q := .sizeCount, scope := .appScreen, rel := .between, forms := [[4, 6]], unit := "", what := "rendered type sizes on an app screen", refines := some .typoSizeCountMax }
  | .typoFontWeightsApp => { q := .fontWeights, scope := .appScreen, rel := .oneOf, forms := [[400, 500, 600], [400, 600]], unit := "", what := "font weights in use on an app screen" }
  | .typoFontWeightsNever => { q := .fontWeights, scope := .appScreen, rel := .never, forms := [[700, 800]], unit := "", what := "font weights never used on an app screen", refines := some .typoFontWeightsApp }
  | .typoLightWeightMinSize => { q := .lightWeightMinSize, scope := .appScreen, rel := .atLeast, forms := [[20]], unit := "px", what := "smallest size at which a light weight may be used" }
  | .typoBodyMinSize => { q := .bodyTextSize, scope := .appScreen, rel := .atLeast, forms := [[13]], unit := "px", what := "body text size on an app screen" }
  | .typoBodySizePt => { q := .bodyTextSizePt, scope := .any, rel := .atLeast, forms := [[9]], unit := "pt", what := "body and data text size, in points" }
  | .typoTextFloor => { q := .textSizeFloor, scope := .appScreen, rel := .atLeast, forms := [[12]], unit := "px", what := "smallest text size on an app screen, labels and meta included" }
  | .typoTitleRatio => { q := .titleToBodyRatio, scope := .appScreen, rel := .between, forms := [[1, 2, 1, 5]], unit := "", what := "card and section title size as a ratio to body text" }
  | .typoLabelRatio => { q := .labelToBodyRatio, scope := .appScreen, rel := .between, forms := [[0, 75, 1]], unit := "", what := "label and meta size as a ratio to body text" }
  | .typoPageTitleRatio => { q := .pageTitleToBodyRatio, scope := .appScreen, rel := .about, forms := [[2]], unit := "", what := "page title size as a ratio to body text" }
  | .typoTileFigureRatio => { q := .tileFigureToBodyRatio, scope := .appScreen, rel := .about, forms := [[2]], unit := "", what := "tile figure size as a ratio to body text" }
  | .typoHeroFigureRatio => { q := .heroFigureToBodyRatio, scope := .appScreen, rel := .between, forms := [[4, 6]], unit := "", what := "the one hero figure size as a ratio to body text" }
  | .typoTopTextRatioMin => { q := .largestTextToBodyRatio, scope := .appScreen, rel := .atLeast, forms := [[1, 9]], unit := "", what := "largest text on a screen as a ratio to body text" }
  | .typoStepMin => { q := .adjacentStepMin, scope := .any, rel := .atLeast, forms := [[25]], unit := "%", what := "smallest step between two adjacent sizes of the scale" }
  | .typoStepMinApp => { q := .adjacentStepMin, scope := .appScreen, rel := .atLeast, forms := [[20]], unit := "%", what := "smallest step between adjacent sizes on an app screen", refines := some .typoStepMin }
  | .typoNearDupGap => { q := .nearDuplicateGap, scope := .any, rel := .under, forms := [[10]], unit := "%", what := "gap under which two different sizes are a near-duplicate" }
  | .typoScaleStepsBest => { q := .scaleStepCount, scope := .any, rel := .between, forms := [[8, 10]], unit := "", what := "steps of a dense defined type scale", role := .target }
  | .typoHeadlineLeading => { q := .headlineLineHeight, scope := .any, rel := .about, forms := [[1, 0]], unit := "", what := "line-height of large headlines (rule sentence)" }
  | .typoHeadlineLeadingBand => { q := .headlineLineHeight, scope := .any, rel := .between, forms := [[1, 0, 1, 1]], unit := "", what := "line-height of headlines at 30px or more (test)", refines := some .typoHeadlineLeading }
  | .typoHeadlineLeadingMax => { q := .headlineLineHeight, scope := .any, rel := .atMost, forms := [[1, 2]], unit := "", what := "highest line-height of a headline at 30px or more (pass line)", refines := some .typoHeadlineLeading }
  | .typoBodyLeading => { q := .bodyLineHeight, scope := .any, rel := .about, forms := [[1, 5]], unit := "", what := "usual line-height of body text" }
  | .typoWideLeadingMin => { q := .wideMeasureLineHeight, scope := .any, rel := .atLeast, forms := [[1, 75, 2], [1, 75]], unit := "", what := "line-height of a wide block of text" }
  | .typoWideMeasure => { q := .wideMeasureThreshold, scope := .any, rel := .atMost, forms := [[75]], unit := "ch", what := "line length above which a block counts as wide" }
  | .typoHeadlineMinSize => { q := .headlineSizeThreshold, scope := .any, rel := .atLeast, forms := [[30]], unit := "px", what := "size from which text counts as a headline for leading" }
  | .typoLeadingOverSize => { q := .leadingOverSize, scope := .any, rel := .between, forms := [[1, 4]], unit := "pt", what := "leading above the type size" }
  | .typoCenteredLines => { q := .centeredBlockLines, scope := .any, rel := .atMost, forms := [[2, 3], [3]], unit := "", what := "lines in a centered block of text" }
  | .typoLineLength => { q := .lineLength, scope := .any, rel := .between, forms := [[45, 75]], unit := "ch", what := "characters per line of a paragraph" }
  | .typoReadingLineLength => { q := .optimalLineLength, scope := .any, rel := .between, forms := [[35, 55]], unit := "ch", what := "characters per line for fastest reading", refines := some .typoLineLength }
  | .typoParagraphWidth => { q := .paragraphWidth, scope := .any, rel := .between, forms := [[20, 35]], unit := "em", what := "paragraph width cap set in em" }
  | .typoParagraphWidthTypical => { q := .paragraphWidth, scope := .any, rel := .about, forms := [[34]], unit := "em", what := "typical paragraph width cap in em", refines := some .typoParagraphWidth }
  | .typoTableRowLength => { q := .tableRowLength, scope := .any, rel := .about, forms := [[120]], unit := "ch", what := "characters in a table row" }
  | .typoReadingContrast => { q := .readingContrastPercent, scope := .any, rel := .atLeast, forms := [[70]], unit := "%", what := "contrast between text and background for long-form reading" }
  | .typoLoudLinksMax => { q := .loudLinkCount, scope := .any, rel := .atMost, forms := [[4]], unit := "", what := "links in the loud blue underline style in one view" }
  | .typoLinkDenseMax => { q := .totalLinkCount, scope := .any, rel := .atMost, forms := [[4]], unit := "", what := "links in a view at or under which it is not link-dense" }
  | .typoSampleWords => { q := .readabilitySampleWords, scope := .any, rel := .exactly, forms := [[100]], unit := "words", what := "words in a readability sample" }
  | .typoGradeTolerance => { q := .gradeLevelTolerance, scope := .any, rel := .atMost, forms := [[1]], unit := "grades", what := "grade levels the copy may differ from its audience" }
  | .typoActiveVoiceMin => { q := .activeVoiceShare, scope := .any, rel := .atLeast, forms := [[80]], unit := "%", what := "share of sentences in active voice" }
  | .typoFontWeightCount => { q := .fontWeightCount, scope := .any, rel := .between, forms := [[2, 3]], unit := "", what := "font weights in use, each with a role" }
  | .typoFontWeightCountBest => { q := .fontWeightCount, scope := .any, rel := .about, forms := [[3]], unit := "", what := "font weights in a better screen", role := .target, refines := some .typoFontWeightCount }
  | .colorStrongTextShareMax => { q := .strongColourTextShare, scope := .appScreen, rel := .under, forms := [[5]], unit := "%", what := "texts of one window in the accent or a state colour" }
  | .colorAccentAreaShareMax => { q := .accentStateAreaShare, scope := .appScreen, rel := .under, forms := [[10]], unit := "%", what := "area of one window in the accent and the state colours, outside the brand's shell region" }
  | .craftMutedSaturationBand => { q := .mutedColourSaturation, scope := .any, rel := .between, forms := [[70, 85]], unit := "%", what := "saturation of a muted colour, as a share of full saturation" }
  | .tableSelectedTint => { q := .selectedRowAccentTint, scope := .any, rel := .between, forms := [[10, 15]], unit := "%", what := "strength of the accent tint that fills a selected row" }
  | .colorSecondTextTier => { q := .secondTextTierOpacity, scope := .any, rel := .about, forms := [[70]], unit := "%", what := "strength of the second tier of text, as a share of the ink" }
  | .typoCapsSpacing => { q := .letterSpacingOfSpacedCapitals, scope := .any, rel := .between, forms := [[0, 5, 0, 10]], unit := "em", what := "letter spacing of small spaced capitals" }
  | .typoTightHeadingMin => { q := .tightHeadingSizeThreshold, scope := .any, rel := .atLeast, forms := [[24]], unit := "px", what := "size from which a heading takes a tighter letter spacing" }
  | .typoHeadingSpacing => { q := .letterSpacingOfLargeHeading, scope := .any, rel := .between, forms := [[0, 1, 0, 2]], unit := "em", what := "tightening of the letter spacing of a large heading" }
  | .gestDividerStrength => { q := .separatorLineStrength, scope := .any, rel := .between, forms := [[8, 15]], unit := "%", what := "strength of a separating line, as a share of the ink" }
  | .tableRowStandard => { q := .tableRowHeight, scope := .any, rel := .exactly, forms := [[48]], unit := "px", what := "height of a table row in the standard band" }
  | .tableRowDense => { q := .tableRowHeight, scope := .any, rel := .exactly, forms := [[40]], unit := "px", what := "height of a table row in the dense band", refines := some .tableRowStandard }
  | .tableCellPadding => { q := .tableCellPadding, scope := .any, rel := .exactly, forms := [[12, 16]], unit := "px", what := "padding of a table cell, vertical by horizontal" }
  | .spaceRadiusPaddingLimit => { q := .nestedRadiusPaddingLimit, scope := .any, rel := .atMost, forms := [[24]], unit := "px", what := "padding up to which a box inside a box takes its radius from its parent" }
  | .affordDisabledOpacity => { q := .disabledControlOpacity, scope := .any, rel := .about, forms := [[50]], unit := "%", what := "strength of a disabled control, as a share of its normal strength" }

def ValueId.all : List ValueId := [
  .affordTopCompetitors, .affordStagedReleaseCycles, .affordNonHoverDifferentiators, .affordStyleDimensionsDiffer, .affordStyleDimensionsDifferTarget, .affordStateChannelsTarget,
  .affordPliancyStates, .affordHitAreaTouch, .affordHitAreaPointer, .affordHitAreaAbsolute, .affordTargetGap, .affordOppositeGap,
  .affordEdgeMargin, .affordEdgeSides, .affordMappingTwist, .affordEffectsPerControl, .affordUniversalIcons, .affordButtonHeights,
  .affordSecondaryActions, .affordPrimaryFills, .affordClicksToHome, .affordWayfindingDepth, .craftFirstImpressionMs, .craftBeautyEaseCorrelation,
  .craftSpacingSampleMin, .craftSpacingScale, .craftAxesConsistent, .craftGradientHueSpan, .craftPropositionalDensity, .craftMeaningsPerElement,
  .craftIconUpscaleChunky, .craftIconUpscaleMax, .craftScreenshotTextMin, .craftExtractedMovesMin, .craftIconStrokeRegular, .craftIconStrokeMedium,
  .colorRelatedSetMin, .colorGreyShades, .colorGreyShadesPass, .colorPrimaryHueCount, .colorPrimaryShades, .colorSemanticShades,
  .colorAccentMax, .colorAccentTarget, .colorNeutralShareApp, .colorLightnessMid, .colorHueRotationRule, .colorHueRotationMax,
  .colorShadeScaleTest, .colorGreySatNever, .colorGreySatBand, .colorGreyHueCool, .colorGreyHueWarm, .colorInkNever,
  .colorTextOpacityMin, .colorTextContrastNormal, .colorTextContrastLarge, .colorNormalTextPx, .colorLargeTextPt, .colorBoldTextPt,
  .colorTextContrastNormalAAA, .colorTextContrastLargeAAA, .colorReadingContrast, .colorBrightHueAngles, .colorNonTextContrast, .colorSeriesMin,
  .colorChannelsFail, .colorChannelsMin, .colorMergedFail, .colorStatusHueGap, .colorHuesDimRule, .colorHuesDimMax,
  .colorHuesDimTarget, .colorDefaultHueBand, .copyInstructionSentencesMax, .copyAuditWordReduction, .copySentenceLabels, .copyRemovableSentences,
  .copyMaxCutRecovery, .copyUnechoedSecondaryFacts, .copySpokenLabels, .copyInternalLeaks, .copyRegisterSwings, .copySampledScreens,
  .copyFaultTokens, .copyTaglineWords, .copyTaglineWordsOuter, .copySalesWords, .copySetPhrases, .copyLongDashes,
  .xconTreatmentsPerRole, .xconDeviationCount, .xconVisualWords, .xconScreensShown, .xconPredictedScreen, .xconSampleValues,
  .xconStepDiffUnder, .xconBlockEdges, .xconNearMiss, .xconTokenMatch, .xconLabelOverlapMin, .xconUtilityItems,
  .xconPagesSampled, .xconFormatsPerDatum, .xconSiblingScreens, .xconLabelOverlapFlag, .dataSearchOrder, .dataOutlierTableMinValues,
  .dataPreattentiveVariables, .dataExceptionalEncodingChannelsMin, .dataLabelValueRunMax, .dataHeadlineChannelsMin, .dataComparatorsMin, .dataLegendRoundTripsMax,
  .dataDirectLabelSeriesMax, .dataSortTableMinRows, .dataFilterCriteriaCount, .dataFilterCriteriaMet, .dataFilterCriteriaThreshold, .dataFilterCombinedConditionsMin,
  .dataRedundantChannelsMin, .dataSingleChannelFails, .dataCategoricalSeriesMin, .dataPieMaxParts, .dataSeriesSplitLimit, .densRareUseFrequency,
  .densInitialOptionsMax, .densLaterStepStart, .densLaterStepControlsTarget, .densMoreRevealGroupsMin, .densLeakedLaterStepControlsMax, .densRareControlsFullWeightMax,
  .densTrimCountNever, .densDenseParentSiblingsMin, .densGroupGapRatioMin, .densGroupingCuesMin, .densMemoryChunkCount, .densMemoryChunkSize,
  .densMemoryChunkSpan, .densRemovableTarget, .densRemovableMax, .densNoiseCategoriesPass, .densNoiseCategoriesMax, .densFlaggedPairsTarget,
  .densPdRedesignMax, .densGlanceSecondsMax, .densCompetingCtasMin, .densCompetingMax, .densAccretionPeriodsMin, .densAccretionOwnersMin,
  .densAvoidableExciseTarget, .densInternalLeaksTarget, .densFrequentTapsMax, .densRareTapsMin, .densAuditedTopTasks, .depthCuesPerControl,
  .depthShadowScaleSteps, .depthShadowStepsMin, .depthSolidShadowBlur, .depthCuesPerPanel, .depthDistinguishingDimensions, .dialogModalTasksPerSession,
  .dialogTerminatingButtons, .dialogPrimaryActionsMax, .dialogScrollDumpItems, .dialogFeatureRichItems, .dialogNestingDepth, .dialogNestedModalCount,
  .dialogAnchorVisible, .dialogPinnedIntersections, .dialogStepsWithoutExit, .dialogCancelableOpSeconds, .dialogCancelEffectSeconds, .dialogDeepStateLevels,
  .dialogWayfindingOnDeep, .emptyInstructionSentencesMax, .emptyGuidanceExamplesMin, .emptyStoryElements, .emptyStoryElementsPass, .errCatADialogsRemaining,
  .errFormatVariantsAccepted, .errChecklistParts, .errChecklistPartsRung5, .errActionOptions, .errConfirmRate, .errConfirmSteps,
  .errUndoDepth, .errBulkUndoEntries, .errLongOpSeconds, .errCancelSeconds, .errCriticalChannels, .errStringExpansion,
  .feedInstantUnder, .feedInstantAtMost, .feedSubtleCueAbout, .feedSubtleCueAtMost, .feedProgressRange, .feedProgressAtMost,
  .feedLongWaitAbove, .feedIndicatorAbove, .feedAckLatencyMax, .feedResponseTypical, .feedAckPercentile, .feedTierCount,
  .feedWaitAbout, .feedWaitAbove, .feedClsTest, .feedClsPass, .feedBlankMax, .feedTransitionAbout,
  .feedTransitionAtMost, .feedRapidInputs, .feedFocusRingWidth, .feedFocusRingMin, .feedFocusRingOffset, .feedFieldRing,
  .feedStateChannels, .formRecallValuesTarget, .formEdgeStringsMin, .formHintSizeGap, .formHintSizeGapNever, .formRejectedSuggestions,
  .formTierPickerOptionsMax, .formRepeatedObjectsMin, .formLanguagesMin, .gestGroupGapRatioStrict, .gestGroupGapRatioPass, .gestHueCountMax,
  .gestHueCountPass, .gestHueCountTarget, .gestChunkGroupMinItems, .gestGroupingCueCountMin, .gestMemoryChunkCount, .gestMemoryChunkSize,
  .gestNavGroupingMinItems, .gestNavMythCutCount, .gestOrientationPopoutMin, .gestRadialSpacingMin, .gestRadialTickIncrement, .hierVisualRankDefectMin,
  .hierEqualTreatmentCollisionsTarget, .hierIdenticalDataPointsFail, .hierSizeRatioLeverMin, .hierEqualLeversMin, .hierSecondaryElementsCount, .hierFontSizeRatioFlag,
  .hierFontSizeRatioCompressed, .hierFontWeightsMax, .hierGreyShadesMax, .hierFontWeightsLeverMin, .hierGreyShadesLeverMin, .hierFontWeightsPairTarget,
  .hierContrastGapSiblingsFlag, .hierLabelValueFieldsMin, .hierUnresolvedLabelPairsTarget, .hierBorderWiden, .hierBorderLightnessStepMax, .hierChannelsDifferMin,
  .hierLongListItemsMin, .hierConsequentialItemPosition, .hierBuriedPositions, .hierTopEmphasisElementsMax, .hierEmphasisShareDilutionBand, .hierEmphasisShareMax,
  .hierEmphasisShareKrugMax, .hierPeerOptionsMin, .hierPriorityMarkersMin, .hierFocalPointsOutsidePathMax, .layRegionWeightRatioMax, .layFocalPointsMax,
  .layThirdsIntersections, .layNaturalWidth, .layStretchViewport, .layLineLength, .layGridEdgeValues, .layHeadlineRatioDesktop,
  .layHeadlineRatioMobile, .layHeadlineRatioMobilePass, .layPercentileBand, .layTextExpansion, .layFigureGroundCues, .layFigureGroundCuesMin,
  .layLateControlsMax, .layLateStepFrom, .layPeerCardGridMin, .navLocateSeconds, .navHeroNamingSeconds, .navWayfindingDepth,
  .navWayfindingDepthApp, .navWayfindingMin, .navAppTopItems, .navSideBarMinWidth, .navTopCategories, .navGroupCueItems,
  .navGroupSpacingRatio, .navFacetSetSize, .navUtilityCount, .navDiffPageSample, .navLocationChannels, .navNameMatchOverlap,
  .navReferenceLevel, .navLowerLevels, .navCompareLevel, .navFlowMinSteps, .methReviewPercentileBounds, .methReviewFixtureItemsMin,
  .spacePaddingProbe, .spaceBandSpacious, .spaceBandStandard, .spaceBandDense, .spaceSampledContainers, .spaceStepGrowth,
  .spaceSampledValues, .spaceDistinctSet, .spaceNearDupTol, .spaceNearDupPairs, .spaceIconPadDelta, .spaceGroupRatio,
  .spaceTouchFloor, .spacePointerFloor, .spaceNeverUnder, .spaceAdjGap, .spaceOppositeGap, .spaceNearTouching,
  .spaceBigTarget, .tableListDiffMinItems, .tableDiffPerRowMin, .tableSortMinRows, .tablePositionMinItems, .tableCritEndPosition,
  .tableMidPosFrom, .tableMidPosToOffset, .tableSelectedCuesMin, .typoTypefaces, .typoSizeCountMax, .typoSizeCountApp,
  .typoFontWeightsApp, .typoFontWeightsNever, .typoLightWeightMinSize, .typoBodyMinSize, .typoBodySizePt, .typoTextFloor,
  .typoTitleRatio, .typoLabelRatio, .typoPageTitleRatio, .typoTileFigureRatio, .typoHeroFigureRatio, .typoTopTextRatioMin,
  .typoStepMin, .typoStepMinApp, .typoNearDupGap, .typoScaleStepsBest, .typoHeadlineLeading, .typoHeadlineLeadingBand,
  .typoHeadlineLeadingMax, .typoBodyLeading, .typoWideLeadingMin, .typoWideMeasure, .typoHeadlineMinSize, .typoLeadingOverSize,
  .typoCenteredLines, .typoLineLength, .typoReadingLineLength, .typoParagraphWidth, .typoParagraphWidthTypical, .typoTableRowLength,
  .typoReadingContrast, .typoLoudLinksMax, .typoLinkDenseMax, .typoSampleWords, .typoGradeTolerance, .typoActiveVoiceMin,
  .typoFontWeightCount, .typoFontWeightCountBest,
  .colorStrongTextShareMax,
  .colorAccentAreaShareMax,
  .craftMutedSaturationBand,
  .tableSelectedTint,
  .colorSecondTextTier,
  .typoCapsSpacing,
  .typoTightHeadingMin,
  .typoHeadingSpacing,
  .gestDividerStrength,
  .tableRowStandard,
  .tableRowDense,
  .tableCellPadding,
  .spaceRadiusPaddingLimit,
  .affordDisabledOpacity
]

end DesignRules
