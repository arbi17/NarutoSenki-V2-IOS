#pragma once
#include "Enums/HeroEnum.h"
#include <cstdint>
#include <string>

/**
 * Upgrades bought with battle coins, in order, for the rest of the match.
 *
 * Every hero has three steps. A step is a power form when the hero has one with
 * finished sprites, otherwise Mastery: more health and more skill damage.
 * Lighter forms (Sage Mode, Nagato) stay free and are not listed here.
 */
struct UpgradeStep
{
	uint32_t cost;
	uint32_t level;
	std::string form; // empty: Mastery
};

constexpr int kUpgradeSteps = 3;
constexpr int kMasteryHPPercent = 5;	 // of maximum health, per step
constexpr int kMasteryDamagePercent = 8; // of skill damage, per step

inline UpgradeStep getUpgradeStep(const std::string &hero, int step)
{
	static const uint32_t kCosts[kUpgradeSteps] = {500, 1000, 1500};
	static const uint32_t kLevels[kUpgradeSteps] = {2, 4, 6};
	constexpr uint32_t kPowerFormCost = 2000;

	if (step == 1)
	{
		if (hero == HeroEnum::Naruto || hero == HeroEnum::SageNaruto)
			return {kPowerFormCost, kLevels[step], HeroEnum::RikudoNaruto};
		if (hero == HeroEnum::Sasuke)
			return {kPowerFormCost, kLevels[step], HeroEnum::ImmortalSasuke};
	}
	return {kCosts[step], kLevels[step], ""};
}
