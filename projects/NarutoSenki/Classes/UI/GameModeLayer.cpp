#include "StartMenu.h"
#include "UI/GameModeLayer.h"
#include "UI/MenuUI.hpp"
#include "UI/ModeMenuButton.hpp"
#include "Constants/UiFlowKeys.hpp"

extern const GameData kDefaultGameData;

// const GameModeData &GameModeData::from(const char *path)
// {
//     GameModeData data = {}
//     return data;
// }

// Shown on the cards, in the order of GameMode
struct ModeCard
{
	const char *icon;
	const char *name;
	const char *note;
};

static const ModeCard kModeCards[] = {
	{"menu_mode_1.png", "1 VS 1", "Duel"},
	{"menu_mode_3.png", "3 VS 3", "Classic"},
	{"menu_mode_4.png", "4 VS 4", "Big teams"},
	{"menu_icon_skull.png", "Hard Core", "4 VS 4, no gear"},
	{"menu_icon_mask.png", "Boss", "Coming later"},
	{"menu_mode_copies.png", "Clone", "A team of you"},
	{"menu_icon_swords.png", "Deathmatch", "Coming later"},
	{"menu_icon_dice.png", "Random", "Deathmatch"},
};

static const char *kDifficultyNames[] = {"Easy", "Normal", "Hard"};
static const char *kDifficultyNotes[] = {
	"Enemies react slowly and often hold back.",
	"Enemies play at an even pace.",
	"Enemies react fast and rarely waste a skill.",
};

static constexpr int kColumns = 4;
static constexpr float kCardWidth = 112, kPanelHeight = 78, kPanelBottom = 18, kStartWidth = 92;

bool GameModeLayer::init()
{
	RETURN_FALSE_IF(!Layer::init());

	addSprites("MenuUI.plist");
	MenuUI::addBackground(this, 120);
	MenuUI::addTitle(this, "Choose a mode");
	initModeData();

	// The grid keeps clear of the camera and is never wider than looks good
	const float room = winSize.width - 2 * MenuUI::side();
	const float gap = min(22.0f, (room - kColumns * kCardWidth) / (kColumns - 1));
	const float gridWidth = kColumns * kCardWidth + (kColumns - 1) * gap;
	const float left = (winSize.width - gridWidth) / 2;
	for (int i = 0; i < GameMode::__Internal_Max_Length; i++)
	{
		const auto &card = kModeCards[i];
		auto mode_btn = ModeMenuButton::create(card.icon, card.name, card.note);
		mode_btn->mode = (GameMode)i;
		mode_btn->setDelegate(this);
		mode_btn->setPosition(Vec2(left + kCardWidth / 2 + (i % kColumns) * (kCardWidth + gap), i < kColumns ? 239 : 148));
		menuButtons[i] = mode_btn;
		addChild(mode_btn);
		if (modes[i].isLocked)
			mode_btn->lock();
	}

	const float panelWidth = gridWidth - kStartWidth - 8;
	addChild(MenuUI::panel(left, kPanelBottom, panelWidth, kPanelHeight), 4);
	modeTitle = BattleUI::label("", left + 10, 83, 15, BattleUI::kGold, 0);
	addChild(modeTitle, 5);
	menuLabel = BattleUI::label("", left + 10, 83, 12, BattleUI::kText, 0);
	addChild(menuLabel, 5);

	initDifficultyMenu(left);

	startButton = MenuUI::button({"menu_start.png", nullptr, "Start", 24, false, 0, kStartWidth / 2},
								 left + gridWidth - kStartWidth / 2, kPanelBottom + kPanelHeight / 2, this, menu_selector(GameModeLayer::onStartClick));
	auto return_btn = MenuUI::button({"menu_button.png", "menu_icon_back.png", "Back", 15, false, 15, 42},
									 winSize.width - MenuUI::side() - 35, winSize.height - 20, this, menu_selector(GameModeLayer::backToMenu));
	auto menu = Menu::create(startButton, return_btn, nullptr);
	menu->setPosition(Vec2(0, 0));
	addChild(menu, 5);

	// The last mode played is ready to start
	setSelect(modes[s_GameMode].isLocked ? GameMode::Classic : s_GameMode);
	return true;
}

void GameModeLayer::initDifficultyMenu(float left)
{
	addChild(BattleUI::label("Bot difficulty", left + 10, 57, 12, BattleUI::kText, 0), 5);

	auto menu = Menu::create();
	menu->setPosition(Vec2(0, 0));
	for (int i = 0; i < 3; i++)
	{
		const string stars = format("menu_stars_{}.png", i + 1);
		auto face = [&](const char *frame, ccColor3B color)
		{
			auto bg = Sprite::createWithSpriteFrameName(frame);
			const auto size = bg->getContentSize();
			auto icon = Sprite::createWithSpriteFrameName(stars.c_str());
			icon->setPosition(Vec2(size.width / 2, 8 * MenuUI::kPixels));
			icon->setScale(0.8f);
			icon->setColor(color);
			bg->addChild(icon);
			bg->addChild(BattleUI::label(kDifficultyNames[i], size.width / 2, 19 * MenuUI::kPixels, 14 * MenuUI::kPixels, color));
			return bg;
		};
		// The disabled picture is the chosen one: it can't be tapped again
		auto item = MenuItemSprite::create(face("menu_level.png", ccc3(190, 170, 146)), face("menu_level_on.png", BattleUI::kText),
										   face("menu_level_on.png", BattleUI::kGold), this, menu_selector(GameModeLayer::onDifficultyClick));
		item->setTag(i);
		item->setScale(BattleUI::kScale);
		item->setPosition(Vec2(left + 116 + i * 79, 57));
		menu->addChild(item);
		difficultyItems.push_back(item);
	}
	addChild(menu, 5);

	difficultyNote = BattleUI::label("", left + 10, 32, 12, ccc3(214, 206, 190), 0);
	addChild(difficultyNote, 5);
	updateDifficultyMenu();
}

void GameModeLayer::updateDifficultyMenu()
{
	int current = static_cast<int>(KTools::getBotDifficulty());
	for (auto item : difficultyItems)
		item->setEnabled(item->getTag() != current);
	difficultyNote->setString(kDifficultyNotes[current]);
}

void GameModeLayer::onDifficultyClick(Ref *sender)
{
	SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/confirm.ogg");

	KTools::setBotDifficulty(toBotDifficulty(((Node *)sender)->getTag()));
	updateDifficultyMenu();
}

void GameModeLayer::onStartClick(Ref *sender)
{
	for (size_t i = 0; i < modes.size(); i++)
	{
		if (modes[i].hasSelected && !modes[i].isLocked)
		{
			SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/confirm.ogg");
			selectMode((GameMode)i);
			return;
		}
	}
}

void GameModeLayer::backToMenu(Ref *sender)
{
	SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/cancel.ogg");

	auto menuScene = Scene::create();
	auto menuLayer = StartMenu::create();
	menuScene->addChild(menuLayer);
	Director::sharedDirector()->replaceScene(TransitionFade::create(1.0f, menuScene));
}

void GameModeLayer::initModeData()
{
	// init mode text data (always English, whatever the phone language is)
	modes[GameMode::OneVsOne] = {"1 VS 1", "Both start with 3,000 coins and extra levels."};
	modes[GameMode::Classic] = {"3 VS 3", "The classic battle, three on each side."};
	modes[GameMode::FourVsFour] = {"4 VS 4", "Four fighters on each side."};
	modes[GameMode::HardCore_4Vs4] = {"Hard Core", "Four on each side, without gear."};
	modes[GameMode::Boss] = {"Boss", "Still in development."};
	modes[GameMode::Clone] = {"Clone", "Your whole team copies your fighter."};
	modes[GameMode::Deathmatch] = {"Deathmatch", "Still in development."};
	modes[GameMode::RandomDeathmatch] = {"Random", "You return as a new fighter each time."};

	// init in developtment game modes
	modes[GameMode::Boss].isLocked = true;
	modes[GameMode::Deathmatch].isLocked = true;

	// init mode handlers
	for (size_t i = 0; i < GameMode::__Internal_Max_Length; i++)
	{
		// data.handler = s_ModeHandlers[i];
	}
}

bool GameModeLayer::pushMode(const GameModeData &data)
{
	return true;
}

void GameModeLayer::removeMode(const GameModeData &data)
{
}

void GameModeLayer::selectMode(GameMode mode)
{
	const auto &data = modes[(size_t)mode];
	if (setSelect(mode))
	{
		for (size_t i = 0; i < modes.size(); i++)
			modes.at(i).isLocked = true;
		CCLOG("Selected %s mode", data.title.c_str());

		s_GameMode = mode;
		// Teammates can be picked wherever there are any. Clone mode fills the
		// team with copies of the player's own fighter.
		bool enableCustomSelect = mode != GameMode::OneVsOne && mode != GameMode::Clone;

		// call lua global function StartMenu.enterSelectLayer
		auto pStack = get_luastack;
		auto state = pStack->getLuaState();
		lua_getglobal(state, UiFlowKeys::kEnterSelectLayer);
		pStack->pushInt(mode);
		pStack->pushBoolean(enableCustomSelect);
		pStack->executeFunction(2);

		auto handler = getGameModeHandler();
		handler->setOldCheats(Cheats);
		handler->init();
	}
}

bool GameModeLayer::setSelect(GameMode mode)
{
	auto &data = modes.at(mode);
	if (!data.isLocked && data.hasSelected)
		return true;

	for (size_t i = 0; i < modes.size(); i++)
		modes.at(i).hasSelected = false;
	data.hasSelected = true;

	for (auto button : menuButtons)
		button->setChosen(button->mode == mode);
	modeTitle->setString(data.title.c_str());
	menuLabel->setString(data.description.c_str());
	menuLabel->setPositionX(modeTitle->getPositionX() + modeTitle->getContentSize().width * modeTitle->getScaleX() + 9);
	startButton->setEnabled(!data.isLocked);
	((Sprite *)startButton->getNormalImage())->setColor(data.isLocked ? ccc3(96, 84, 84) : ccc3(255, 255, 255));
	return false;
}
