#pragma once
#include "Data/Fonts.h"

#define FONT_NAME "Microsoft YaHei"

// Game

#define RES_X 570
#define RES_y 320

#define kSpeedBase 480 / 1280

extern int Cheats;
#define kMaxCheats 7

#define kFlogCount 6
#define kComCount 5
#define MapPosCount 3

// Width of the ground behind each base, where fighters appear and heal
#define kBaseGroundWidth 160
#define kMapWidth getGameLayer()->getMapWidth()

// Match pace. All values are safe to change here.
// Walking speed in percent, faster because the maps are longer
#define kFighterSpeedPercent 125
#define kMinionSpeedPercent 140

// Towers hurt every enemy within kTowerRange of their center once a second
#define kTowerRange 160
#define kTowerHitFighter 100
#define kTowerHitMinion 50
// Computer fighters leave a tower's area below this health, in percent
#define kTowerCautionPercent 40

// Damage to towers grows by this much per minute, in percent
#define kTowerDamagePerMinute 60
#define kTowerDamageFrom 3 // minutes
#define kTowerDamageTimeMax 900

// Experience: share of the old reward for a tower, and change per level of difference for a defeat
#define kTowerExpPercent 40
#define kLevelGapExpPercent 25

// Help for the team with fewer towers, for each tower it is behind, until kComebackEnd
#define kComebackTowerPercent 60 // its towers hit harder
#define kComebackRebornPercent 30 // its fighters return sooner
#define kComebackEnd 10 // minutes; after this towers also hit half as hard

// UI

// Layer order
#define kBgOrder 0
#define kGameLayerOrder 1
#define kHudLayerOrder 2

// Game layer children order
#define kMapOrder -5000
#define kShadowOrder -4000
#define kCutOrder 1000
#define kcharacterOrder 2
#define kBulletOrder 3
#define kDamageEffectOrder 100
#define kNumberOrder 200
#define kSkillEffectOrder 300
#define kFontOrder 400

#define DETAIL_NS_BEGIN \
	namespace detail    \
	{
#define DETAIL_NS_END }

#define ACTION_CONSTANT_NS_BEGIN \
	namespace ActionConstant     \
	{
#define ACTION_CONSTANT_NS_END }
