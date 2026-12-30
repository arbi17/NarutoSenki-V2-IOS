#pragma once
#include <algorithm>
#include <cstdint>
#include <random>

/**
 * Human-like limits for computer-controlled heroes.
 *
 * Every hero keeps its own perform() logic. This layer only decides how soon,
 * and how reliably, a bot acts on what perform() asks for.
 * It never touches health, damage, cooldowns, chakra or speed.
 */
enum class BotDifficulty : uint8_t
{
	Easy,
	Normal,
	Hard,
};

struct BotTuning
{
	float reactMin, reactMax;	  // delay before a skill or ultimate, in seconds
	float attackMin, attackMax;	  // delay before starting a normal attack on a hero
	float passChance;			  // chance to pass up a skill that is ready
	float passTime;				  // how long a passed-up skill is ignored
	float skillGap;				  // pause between two skills
	float escapeChance;			  // chance to try a substitution in one combo
	float escapeMin, escapeMax;	  // delay before that substitution
	int courage;				  // combat points: a higher value retreats later
	uint32_t upgradeReserve;	  // spare coins to keep before buying an upgrade
};

inline const BotTuning &getBotTuning(BotDifficulty level)
{
	static const BotTuning kTunings[] = {
		{0.60f, 0.90f, 0.45f, 0.90f, 0.50f, 4.0f, 3.0f, 0.25f, 0.70f, 1.10f, 3000, 500}, // Easy
		{0.30f, 0.50f, 0.15f, 0.40f, 0.25f, 2.5f, 1.5f, 0.55f, 0.40f, 0.70f, 1000, 0}, // Normal
		{0.15f, 0.25f, 0.05f, 0.15f, 0.05f, 1.0f, 0.5f, 0.85f, 0.20f, 0.35f, 0, 0},	   // Hard
	};
	return kTunings[static_cast<size_t>(level)];
}

// Unknown or missing saved values mean Normal
inline BotDifficulty toBotDifficulty(int value)
{
	return value >= 0 && value <= 2 ? static_cast<BotDifficulty>(value) : BotDifficulty::Normal;
}

class BotBrain
{
public:
	enum Skill : uint8_t
	{
		Skill1,
		Skill2,
		Skill3,
		Ougis1,
		Ougis2,
		SkillCount,
		NormalAttack = SkillCount,
		None,
	};

	// Ready skills that perform() can't see during this decision
	bool isHidden[SkillCount] = {};

	void setTuning(const BotTuning &value) { tuning = &value; }
	const BotTuning &getTuning() const { return *tuning; }

	// Forget pending plans, e.g. after a respawn. The clock keeps running.
	void reset()
	{
		pending = None;
		nextSkillAt = clock;
		std::fill(std::begin(ignoredUntil), std::end(ignoredUntil), 0.0);
		inCombo = false;
	}

	void tick(float dt) { clock += dt; }

	// False while the bot is between skills, or has decided to pass this one up
	bool isConsidering(Skill skill) const
	{
		return clock >= nextSkillAt && clock >= ignoredUntil[skill];
	}

	// Called each time perform() asks for an attack. True once the bot has reacted.
	bool isReady(Skill action, bool instant = false)
	{
		if (instant && action == NormalAttack)
		{
			pending = None;
			return true;
		}

		// A plan is dropped if the opening has been gone for a while
		if (pending != action || clock - lastAsked > kForget)
		{
			if (action != NormalAttack && roll(0, 1) < tuning->passChance)
			{
				ignoredUntil[action] = clock + tuning->passTime;
				pending = None;
				return false;
			}
			pending = action;
			readyAt = clock + (action == NormalAttack
								   ? roll(tuning->attackMin, tuning->attackMax)
								   : roll(tuning->reactMin, tuning->reactMax));
		}
		lastAsked = clock;
		// Half a frame of tolerance for the rounding of dt
		return clock + 0.008 >= readyAt;
	}

	void onAction(Skill action)
	{
		pending = None;
		if (action != NormalAttack)
			nextSkillAt = clock + tuning->skillGap;
	}

	// Called while the bot is being hit and could escape. Decided once per combo.
	bool isEscaping()
	{
		if (!inCombo || clock - lastHurt > kComboEnd)
		{
			inCombo = true;
			willEscape = roll(0, 1) < tuning->escapeChance;
			escapeAt = clock + roll(tuning->escapeMin, tuning->escapeMax);
		}
		lastHurt = clock;
		return willEscape && clock + 0.008 >= escapeAt;
	}

private:
	static constexpr double kForget = 0.4;
	static constexpr double kComboEnd = 0.6;

	// Separate from rand(), which the game reseeds with the current second
	static float roll(float min, float max)
	{
		static std::mt19937 engine{std::random_device{}()};
		return min + (max - min) * (engine() / 4294967296.0f);
	}

	const BotTuning *tuning = &getBotTuning(BotDifficulty::Normal);
	double clock = 0;
	double nextSkillAt = 0;
	double ignoredUntil[SkillCount] = {};
	Skill pending = None;
	double readyAt = 0;
	double lastAsked = 0;
	bool inCombo = false;
	bool willEscape = false;
	double escapeAt = 0;
	double lastHurt = 0;
};
