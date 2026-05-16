import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { Theme } from '@/config/theme';
import { OPPORTUNITY_STAGES } from '@/utils/constants';

interface StageProgressProps {
  currentStage: string;
  showLabel?: boolean;
}

export const StageProgress: React.FC<StageProgressProps> = ({
  currentStage,
  showLabel = true,
}) => {
  const stages = Object.entries(OPPORTUNITY_STAGES).filter(
    ([key]) => key !== 'closed_lost'
  );
  const currentIndex = stages.findIndex(([key]) => key === currentStage);

  return (
    <View style={styles.container}>
      <View style={styles.progressBar}>
        {stages.map(([key, config], index) => {
          const isActive = index <= currentIndex;
          const isLast = index === stages.length - 1;

          return (
            <View key={key} style={styles.stageWrapper}>
              <View style={styles.stageContainer}>
                <View
                  style={[
                    styles.stageDot,
                    isActive && { backgroundColor: config.color },
                  ]}
                />
                {!isLast && (
                  <View
                    style={[
                      styles.stageLine,
                      isActive && { backgroundColor: config.color },
                    ]}
                  />
                )}
              </View>
              {showLabel && (
                <Text
                  style={[
                    styles.stageLabel,
                    index <= currentIndex && styles.activeStageLabel,
                  ]}
                  numberOfLines={1}
                >
                  {config.label}
                </Text>
              )}
            </View>
          );
        })}
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    paddingVertical: Theme.spacing.md,
  },
  progressBar: {
    flexDirection: 'row',
    alignItems: 'flex-start',
  },
  stageWrapper: {
    flex: 1,
    alignItems: 'center',
  },
  stageContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    height: 20,
  },
  stageDot: {
    width: 12,
    height: 12,
    borderRadius: 6,
    backgroundColor: Theme.colors.border,
    zIndex: 1,
  },
  stageLine: {
    flex: 1,
    height: 2,
    backgroundColor: Theme.colors.border,
    marginHorizontal: -Theme.spacing.xs,
  },
  stageLabel: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
    marginTop: Theme.spacing.xs,
    textAlign: 'center',
    maxWidth: 60,
  },
  activeStageLabel: {
    color: Theme.colors.text,
    fontWeight: '600',
  },
});

export default StageProgress;
