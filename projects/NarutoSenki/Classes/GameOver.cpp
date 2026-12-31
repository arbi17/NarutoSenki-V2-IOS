#include "GameOver.h"
#include "GameLayer.h"
#include "Core/Hero.hpp"
#include "GameMode/GameModeImpl.h"
#include "UI/Battle/BattleWindow.hpp"
#include <algorithm>

// A place on the result paper (300 x 238), counted from its top left corner like in battle_window_art.py
static Vec2 onPaper(float x, float y)
{
	return Vec2(winSize.width / 2 - 150 + x, winSize.height / 2 + 108 - y);
}

static bool isListed(CharacterBase *hero)
{
	if (hero->isClone() || hero->isSummon() || hero->isKugutsu() || hero->isGuardian())
		return false;
	return Cheats < kMaxCheats || !hero->isNotPlayer(); // 4v4
}

GameOver::GameOver()
{
	_isWin = false;
	finnalScore = 0;
}

GameOver::~GameOver()
{
	AnimationCache::purgeSharedAnimationCache();
	SpriteFrameCache::sharedSpriteFrameCache()->removeUnusedSpriteFrames();
	TextureCache::sharedTextureCache()->removeUnusedTextures();
}

bool GameOver::init(RenderTexture *snapshoot)
{
	RETURN_FALSE_IF(!Layer::init());

	SimpleAudioEngine::sharedEngine()->stopAllEffects();
	SimpleAudioEngine::sharedEngine()->stopBackgroundMusic(true);

	auto bgTexture = snapshoot->getSprite()->getTexture();
	auto bg = Sprite::createWithTexture(bgTexture);
	bg->setAnchorPoint(Vec2(0, 0));
	bg->setFlipY(true);
	addChild(bg, 0);

	auto blend = LayerColor::create(ccc4(0, 0, 0, 150), winSize.width, winSize.height);
	addChild(blend, 1);

	BattleWindow::load();
	result_bg = Sprite::createWithSpriteFrameName("window_result.png");
	result_bg->setScale(0.5f);
	result_bg->setPosition(Vec2(winSize.width / 2, winSize.height / 2 - 11));
	addChild(result_bg, 4);

	auto su = ScaleTo::create(0.2f, 1.0);
	auto call = CallFunc::create(std::bind(&GameOver::listResult, this));
	auto seq = newSequence(su, call);
	result_bg->runAction(seq);

	return true;
}

void GameOver::listResult()
{
	if (getGameLayer()->_isHardCoreGame)
		SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/battle_over1.ogg");

	else
		SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/battle_over.ogg");

	auto currPlayer = getGameLayer()->currentPlayer;
	auto half = Sprite::createWithSpriteFrameName(format("{}_half.png", currPlayer->getName()).c_str());

	if (currPlayer->getName() == HeroEnum::Konan ||
		currPlayer->getName() == HeroEnum::Karin ||
		currPlayer->getName() == HeroEnum::Suigetsu ||
		currPlayer->getName() == HeroEnum::Hidan ||
		currPlayer->getName() == HeroEnum::Tobirama ||
		currPlayer->getName() == HeroEnum::Tsunade ||
		currPlayer->getName() == HeroEnum::Kankuro ||
		currPlayer->getName() == HeroEnum::SageJiraiya ||
		currPlayer->getName() == HeroEnum::Minato ||
		currPlayer->getName() == HeroEnum::Tobi ||
		currPlayer->getName() == HeroEnum::Lee ||
		currPlayer->getName() == HeroEnum::RockLee ||
		currPlayer->getName() == HeroEnum::Hinata ||
		currPlayer->getName() == HeroEnum::Asuma ||
		currPlayer->getName() == HeroEnum::Chiyo ||
		currPlayer->getName() == HeroEnum::Kisame)
	{
		half->setFlipX(true);
	}

	// The fighter stands inside the window at the right
	const float windowWidth = 105, windowHeight = 216;
	auto stencil = BattleUI::rect(0, windowHeight / 2, windowWidth, windowHeight, ccWHITE);
	auto window = ClippingNode::create(stencil);
	window->setPosition(onPaper(188, 227));
	half->setAnchorPoint(Vec2(1, 0));
	half->setPosition(Vec2(windowWidth, 0));
	window->addChild(half);
	addChild(window, 5);

	auto addInk = [&](const string &text, float x, float y, float size, ccColor3B color)
	{
		auto place = onPaper(x, y);
		addChild(BattleUI::ink(text, place.x, place.y, size, color), 7);
	};
	addInk("Result", 84, 22, 26, BattleUI::kInk);
	addInk("Kills", 60, 45, 11, BattleUI::kFadedInk);
	addInk("Deaths", 88, 45, 11, BattleUI::kFadedInk);
	addInk("Frogs", 117, 45, 11, BattleUI::kFadedInk);
	addInk(GAMEOVER_VER, 166, 45, 10, BattleUI::kFadedInk);

	int _hour = getGameLayer()->_minute / 60;
	int _minute = getGameLayer()->_minute % 60;

	auto tempTime = format("{:02d}:{:02d}:{:02d}", _hour, _minute, getGameLayer()->_second);
	auto timeBG = BattleWindow::board("window_time.png", tempTime.c_str(), 17, BattleUI::kText);
	timeBG->setPosition(onPaper(240.5f, 177));
	addChild(timeBG, 6);

	uint32_t _totalSecond = getGameLayer()->_minute * 60 + getGameLayer()->_second;
	float resultScore = 0;
	uint32_t killDead = currPlayer->getKillNum() - currPlayer->_deadNum;

	// Verify that the game time is valid
	if (_totalSecond != getGameLayer()->getTotalTime())
	{
		SimpleAudioEngine::sharedEngine()->stopBackgroundMusic(true);
		Director::sharedDirector()->end();
		return;
	}

	if (getGameLayer()->_isHardCoreGame)
	{
		if (_totalSecond > 900)
			resultScore = ((killDead / (_totalSecond / 60.0f)) / 3) * 100;
		else
			resultScore = ((killDead - ((_totalSecond / 60.0f - 15) * 3)) / 45) * 100;
	}
	else
	{
		if (_totalSecond > 600)
			resultScore = ((killDead / (_totalSecond / 60.0f)) / 4) * 100;
		else
			resultScore = ((killDead - ((_totalSecond / 60.0f - 10) * 4)) / 40) * 100;
	}

	if (_totalSecond < 1 * 60 + 5 && _isWin)
	{
		SimpleAudioEngine::sharedEngine()->stopBackgroundMusic(true);
		Director::sharedDirector()->end();
		return;
	}

	uint32_t konohaKill = 0;
	uint32_t akatsukiKill = 0;

	// Our team first, then the enemies
	vector<Hero *> listed;
	for (auto hero : getGameLayer()->_CharacterArray)
	{
		if (!isListed(hero))
			continue;
		if (hero->_isControlled)
		{
			hero->_isControlled = false;
			hero->changeGroup();
		}
		listed.push_back(hero);
	}
	std::stable_partition(listed.begin(), listed.end(), [&](Hero *hero) { return hero->getGroup() == currPlayer->getGroup(); });

	const float rowHeight = std::min(24.0f, 168.0f / std::max<size_t>(listed.size(), 1)); // eight fighters fit
	float rowTop = 52;
	bool isOwnTeam = true;

	for (auto hero : listed)
	{
		auto avator_small = Sprite::createWithSpriteFrameName(format("{}_small.png", hero->getName()).c_str());

		uint32_t realKillNum = hero->getKillNum();

		if (hero->isKonohaGroup())
		{
			konohaKill += realKillNum;
		}
		else
		{
			akatsukiKill += realKillNum;
		}

		const bool isOwn = hero->getGroup() == currPlayer->getGroup();
		if (isOwnTeam && !isOwn)
			rowTop += 5; // a space between the teams
		isOwnTeam = isOwn;

		// A paper slip in the team's color, gold for the player
		const auto row = onPaper(5, rowTop + rowHeight / 2);
		addChild(BattleUI::rect(row.x, row.y, 176, rowHeight - 1, isOwn ? BattleUI::kOwn : BattleUI::kEnemy), 6);
		addChild(BattleUI::rect(row.x + 3, row.y, 172, rowHeight - 3, hero == currPlayer ? ccc3(255, 226, 142) : ccc3(240, 224, 190)), 6);

		avator_small->setAnchorPoint(Vec2(0, 0.5f));
		avator_small->setScale((rowHeight - 3) / avator_small->getContentSize().height);
		avator_small->setPosition(Vec2(row.x + 3, row.y));
		addChild(avator_small, 7);

		const float fontSize = rowHeight < 22 ? 15 : 17;
		addChild(BattleUI::ink(std::to_string(realKillNum), row.x + 55, row.y, fontSize), 7);
		addChild(BattleUI::ink(std::to_string(hero->_deadNum), row.x + 83, row.y, fontSize), 7);
		addChild(BattleUI::ink(std::to_string(hero->_flogNum), row.x + 112, row.y, fontSize), 7);

		for (size_t j = 0; j < 3; j++)
		{
			const float x = row.x + 128 + j * 16;
			addChild(BattleUI::rect(x, row.y, 15, 15, BattleUI::kInk), 7);
			if (j >= hero->getGearArray().size())
				continue;
			auto gearIcon = Sprite::createWithSpriteFrameName(format("gear_{:02d}.png", (int)hero->getGearArray()[j]).c_str());
			gearIcon->setPosition(Vec2(x + 7.5f, row.y));
			gearIcon->setScale(0.44f);
			addChild(gearIcon, 8);
		}

		rowTop += rowHeight;	}

	if (_totalSecond > 900 && getGameLayer()->_isSurrender)
	{
		if (currPlayer->getGroup() == Group::Konoha)
		{
			if (konohaKill > akatsukiKill)
				_isWin = true;
		}
		else
		{
			if (akatsukiKill > konohaKill)
				_isWin = true;
		}
	}

	if (Cheats < kMaxCheats)
	{
		// Verify that the game total kills is valid
		if ((akatsukiKill + konohaKill) != getGameLayer()->getTotalKills())
		{
			SimpleAudioEngine::sharedEngine()->stopBackgroundMusic(true);
			Director::sharedDirector()->end();
			return;
		}

		uint32_t realKillNum = currPlayer->getKillNum();

		string tempReward = getGameLayer()->_isHardCoreGame ? "FDDD\24" : "ONNN\24";
		KTools::decode(tempReward);

		uint32_t coins = KTools::readCoinFromSQL();
		uint32_t rewardNum;
		if (_isWin)
			rewardNum = realKillNum * 75 + to_int(tempReward.c_str());
		else
			rewardNum = realKillNum * 50;

		const char *extraCoin;
		uint32_t tempCoin;
		if (_isWin)
		{
			string tempEtra = "idd4";
			KTools::decode(tempEtra);
			tempCoin = rewardNum + coins + to_int(tempEtra.c_str());
			extraCoin = "+500";
		}
		else
		{
			tempCoin = rewardNum + coins;
			extraCoin = "+0";
		}

		KTools::saveToSQLite("GameRecord", "coin", std::to_string(tempCoin).c_str(), false);

		auto coinBG = Sprite::createWithSpriteFrameName("window_coins.png");
		coinBG->setPosition(onPaper(240.5f, 207));
		coinBG->addChild(BattleUI::label(std::to_string(rewardNum), 24, 24, 19, BattleUI::kGold, 0));
		coinBG->addChild(BattleUI::label(string("Bonus ") + extraCoin, 24, 10, 13, BattleUI::kText, 0));
		addChild(coinBG, 6);
	}

	const char *grade = nullptr;
	bool isEnableSROrBetter = getGameLayer()->_isHardCoreGame && getGameLayer()->_isRandomChar && !getGameLayer()->_enableGear;

	if (_isWin)
	{
		if (resultScore >= 140 && isEnableSROrBetter)
			grade = "SSSR";
		else if (resultScore >= 120 && isEnableSROrBetter)
			grade = "SSR";
		else if (resultScore >= 100 && isEnableSROrBetter)
			grade = "SR";
		else if (resultScore >= 140)
			grade = "SSS";
		else if (resultScore >= 120)
			grade = "SS";
		else if (resultScore >= 100)
			grade = "S";
		else if (resultScore >= 80)
			grade = "A";
		else if (resultScore >= 60)
			grade = "B";
		else
			grade = "C";
	}
	else if (!_isWin)
	{
		grade = "Defeat";
	}

	if (grade)
	{
		Sprite *seal;
		if (!_isWin)
			seal = BattleWindow::board("window_defeat.png", grade, 21, BattleUI::kText);
		else if (strlen(grade) == 1)
			seal = BattleWindow::board("window_grade.png", grade, 32, BattleUI::kGold);
		else
			seal = BattleWindow::board("window_grade_wide.png", grade, 30, BattleUI::kGold);
		seal->setPosition(onPaper(289 - seal->getContentSize().width / 2, 145));
		addChild(seal, 7);

		if (_isWin && getGameLayer()->_isHardCoreGame)
		{
			// finnalScore = resultScore + float(currPlayer->_flogNum) / 100;
			// auto recordString = format("{0.2f}Pts", finnalScore);
			// auto recordScore = CCLabelBMFont::create(recordString.c_str(), Fonts::Default);
			// recordScore->setAnchorPoint(Vec2(1, 0.5f));
			// recordScore->setPosition(Vec2(recordSprite->getPositionX() + recordSprite->getContentSize().width, recordSprite->getPositionY() - 7));
			// recordScore->setScale(0.35f);
			// addChild(recordScore, 10);

			// upload_btn = MenuItemSprite::create(Sprite::createWithSpriteFrameName("upload_btn.png"), Sprite::createWithSpriteFrameName("upload_btn.png"), nullptr, this, menu_selector(GameOver::onUPloadBtn));
			// Menu *upMenu = Menu::create(upload_btn, nullptr);
			// upload_btn->setAnchorPoint(Vec2(1.0, 0));
			// upMenu->setPosition(Vec2(winSize.width / 2 + result_bg->getContentSize().width / 2 - 14, winSize.height / 2 + result_bg->getContentSize().height / 2 - 62));
			// addChild(upMenu, 7);

			// detailRecord = format("{:02d}:{:02d},{},{},{}", _minute, getGameLayer()->_second, currPlayer->getKillNum(), currPlayer->_deadNum, currPlayer->_flogNum);
		}
		if (Cheats < kMaxCheats)
		{
			// getName() returns a copy, so keep it alive while resultChar points into it
			string playerName = currPlayer->getName();
			resultChar = playerName.c_str();
			if (currPlayer->getName() == HeroEnum::SageNaruto)
				resultChar = HeroEnum::Naruto;
			else if (currPlayer->getName() == HeroEnum::RikudoNaruto)
				resultChar = HeroEnum::Naruto;
			else if (currPlayer->getName() == HeroEnum::SageJiraiya)
				resultChar = HeroEnum::Jiraiya;
			else if (currPlayer->getName() == HeroEnum::ImmortalSasuke)
				resultChar = HeroEnum::Sasuke;
			else if (currPlayer->getName() == HeroEnum::RockLee)
				resultChar = HeroEnum::Lee;
			else if (currPlayer->getName() == HeroEnum::Nagato)
				resultChar = HeroEnum::Pain;

			if (_isWin)
			{
				int winNum = KTools::readWinNumFromSQL(resultChar);
				if (resultScore >= 140)
					winNum += 3;
				else if (resultScore >= 120)
					winNum += 2;
				else
					winNum += 1;

				auto realWin = std::to_string(winNum);
				KTools::saveSQLite("CharRecord", "name", resultChar, "column1", realWin, false);

				if (getGameLayer()->_isRandomChar && resultScore >= 120)
				{
					if (currPlayer->_isControlled)
					{
						currPlayer->_isControlled = false;
						currPlayer->changeGroup();
					}

					for (auto hero : getGameLayer()->_CharacterArray)
					{
						if (hero->isClone() ||
							hero->isPlayer() ||
							hero->isSummon() ||
							hero->isKugutsu() ||
							hero->isGuardian())
						{
							continue;
						}

						if (hero->_isControlled)
						{
							hero->_isControlled = false;
							hero->changeGroup();
						}

						if (hero->getGroup() == currPlayer->getGroup())
						{
							int winNum2 = KTools::readWinNumFromSQL(hero->getName().c_str());
							if (resultScore >= 140)
								winNum2 += 2;
							else
								winNum2 += 1;

							auto realWin2 = std::to_string(winNum2);
							KTools::saveSQLite("CharRecord", "name", hero->getName().c_str(), "column1", realWin2, false);
						}
					}
				}

				auto bestTime = KTools::readSQLite("CharRecord", "name", resultChar, "column3");
				if (bestTime.empty())
				{
					KTools::saveSQLite("CharRecord", "name", resultChar, "column3", tempTime, false);
				}
				else
				{
					int recordHour = to_int(bestTime.substr(0, 2).c_str());
					int recordMinute = to_int(bestTime.substr(3, 2).c_str());
					int recordSecond = to_int(bestTime.substr(6, 2).c_str());

					int recordTime = recordHour * 60 * 60 + recordMinute * 60 + recordSecond;
					int currentTime = getGameLayer()->_minute * 60 + getGameLayer()->_second;
					bool isNewRecord = currentTime < recordTime;

					if (isNewRecord)
					{
						KTools::saveSQLite("CharRecord", "name", resultChar, "column3", tempTime, false);
					}
				}
			}
		}
	}

	Menu *overMenu = Menu::create(BattleWindow::closeButton(this, menu_selector(GameOver::onBackToMenu)), nullptr);
	overMenu->setPosition(Vec2(winSize.width / 2 + 123, winSize.height / 2 + 85));
	addChild(overMenu, 9);

	getGameLayer()->_isSurrender = false;

	getGameModeHandler()->onGameOver();
}

void GameOver::onUPloadBtn(Ref *sender)
{
	auto tip = CCTips::create("ServerMainten");
	addChild(tip, 5000);
}

void GameOver::onBackToMenu(Ref *sender)
{
	if (!exitLayer)
	{
		SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/select.ogg");
		exitLayer = BattleWindow::confirm("Quit and return to the main menu.", this,
										  menu_selector(GameOver::onLeft), menu_selector(GameOver::onCancel));
		addChild(exitLayer, 500);
	}
}

void GameOver::onLeft(Ref *sender)
{
	SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/confirm.ogg");

	getGameLayer()->_isExiting = true;
	Director::sharedDirector()->popScene();
}

void GameOver::onCancel(Ref *sender)
{
	SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/cancel.ogg");
	exitLayer->removeFromParent();
	exitLayer = nullptr;
}

GameOver *GameOver::create(RenderTexture *snapshoot)
{
	GameOver *pl = new GameOver();
	if (pl && pl->init(snapshoot))
	{
		pl->autorelease();
		return pl;
	}
	else
	{
		delete pl;
		return nullptr;
	}
}
