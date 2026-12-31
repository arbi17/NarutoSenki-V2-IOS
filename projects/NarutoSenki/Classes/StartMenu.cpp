#include "StartMenu.h"
#include "UI/MenuUI.hpp"

static constexpr float kNoticeHeight = 26;

GameMode s_GameMode = GameMode::Classic;
std::array<std::unique_ptr<IGameModeHandler>, GameMode::__Internal_Max_Length> s_ModeHandlers = {
	std::make_unique<Mode1v1>(),
	std::make_unique<Mode3v3>(),
	std::make_unique<Mode4v4>(),
	std::make_unique<ModeHardCore>(),
	std::make_unique<ModeBoss>(),
	std::make_unique<ModeClone>(false),
	std::make_unique<ModeDeathmatch>(),
	std::make_unique<ModeRandomDeathmatch>(),
};
int Cheats = 0;
bool enableCustomSelect = false;

StartMenu::StartMenu()
{
	exitLayer = nullptr;
	noticeLabel = nullptr;
}

bool StartMenu::init()
{
	RETURN_FALSE_IF(!Layer::init());

	addSprites("Menu.plist");
	addSprites("Result.plist");
	addSprites("NamePlate.plist");
	addSprites("MenuUI.plist");

	MenuUI::addBackground(this, 0);
	addFighter();
	MenuUI::addTitle(this, "Main Menu");

	// Every entry is on the screen at once, below each other
	const float left = MenuUI::side();
	auto menu = Menu::create();
	menu->setPosition(Vec2(0, 0));
	menu->addChild(MenuUI::button({"menu_sign_main.png", "menu_icon_battle.png", "Battle", 28, true, 27, 110, 2},
								  left + 89, 254, this, menu_selector(StartMenu::onTrainingBtn)));
	menu->addChild(MenuUI::button({"menu_sign.png", "menu_icon_network.png", "Network", 19, true, 20, 88},
								  left + 75, 208, this, menu_selector(StartMenu::onNetworkBtn)));
	menu->addChild(MenuUI::button({"menu_sign.png", "menu_icon_credits.png", "Credits", 19, true, 20, 88},
								  left + 75, 171, this, menu_selector(StartMenu::onCreditsBtn)));
	menu->addChild(MenuUI::button({"menu_sign.png", "menu_icon_exit.png", "Exit", 19, true, 20, 88},
								  left + 75, 134, this, menu_selector(StartMenu::onExitBtn)));
	menu->addChild(MenuUI::button({"menu_button.png", "menu_icon_news.png", "News", 14, false, 14, 43},
								  left + 36, 98, this, menu_selector(StartMenu::onNewsBtn)));
	menu->addChild(MenuUI::button({"menu_button.png", "menu_icon_login.png", "Login", 14, false, 14, 43},
								  left + 112, 98, this, menu_selector(StartMenu::onLoginBtn)));
	addChild(menu, 5);

	setNotice();
	scheduleUpdate();

	return true;
}

// The game's own pictures of the hero, one after another, in front of a painted scroll
void StartMenu::addFighter()
{
	const float x = winSize.width - MenuUI::side() - 135;
	auto scroll = BattleUI::sprite("menu_picture.png");
	scroll->setPosition(Vec2(x, 172));
	addChild(scroll, 1);

	auto fighter = Sprite::createWithSpriteFrameName("avator1.png");
	fighter->setAnchorPoint(Vec2(0.5f, 0));
	fighter->setPosition(Vec2(x, kNoticeHeight));
	fighter->setOpacity(0);
	addChild(fighter, 2);

	Vector<FiniteTimeAction *> list;
	for (int i = 1; i < 5; i++)
	{
		auto frames = Vector<SpriteFrame *>();
		frames.pushBack(getSpriteFrame("avator{}.png", i));
		list.pushBack(Animate::create(Animation::createWithSpriteFrames(frames, 0.01f)));
		list.pushBack(FadeIn::create(0.6f));
		list.pushBack(DelayTime::create(3.0f));
		list.pushBack(FadeOut::create(0.4f));
	}
	fighter->runAction(RepeatForever::create(Sequence::create(list)));
}

void StartMenu::onEnter()
{
	Layer::onEnter();
	// SimpleAudioEngine::sharedEngine()->end();
	SimpleAudioEngine::sharedEngine()->stopBackgroundMusic(true);

	if (UserDefault::sharedUserDefault()->getBoolForKey("isBGM"))
	{
		SimpleAudioEngine::sharedEngine()->playBackgroundMusic(MENU_MUSIC, true);
	}
}

void StartMenu::onExit()
{
	Layer::onExit();
	// Keep audio engine alive across scene transitions (e.g. Credits),
	// otherwise newly started BGM can be cut off when StartMenu exits.
}

void StartMenu::showTip(const char *key)
{
	auto tip = CCTips::create(key);
	tip->setPosition(Vec2(winSize.width * 0.42f, 44));
	addChild(tip, 5000);
}

void StartMenu::onLoginBtn(Ref *sender)
{
	showTip("ServerMainten");
}

void StartMenu::onNetworkBtn(Ref *sender)
{
	SimpleAudioEngine::sharedEngine()->playEffect(NETWORK_SOUND);
	showTip("ComingSoon");
}

void StartMenu::update(float dt)
{
	if (!noticeLabel)
		return;

	const float width = noticeLabel->getContentSize().width * noticeLabel->getScaleX();
	const float x = noticeLabel->getPositionX() - 36 * dt;
	noticeLabel->setPositionX(x >= -width ? x : noticeWidth);
}

// The news line along the bottom, with the version at its end
void StartMenu::setNotice()
{
	const float left = MenuUI::side(), textY = kNoticeHeight / 2 + 1;
	addChild(MenuUI::rect(winSize.width, kNoticeHeight, ccc3(24, 16, 22), 235), 3);
	auto edge = MenuUI::rect(winSize.width, 1, ccc3(140, 96, 40), 255);
	edge->setPositionY(kNoticeHeight);
	addChild(edge, 3);
	addChild(BattleUI::label(VERSION_CODE, winSize.width - left, textY, 12, BattleUI::kGold, 1), 5);

	noticeWidth = winSize.width - 2 * left - 56;
	auto clipper = ClippingNode::create();
	clipper->setStencil(MenuUI::rect(noticeWidth, kNoticeHeight, ccc3(255, 255, 255), 255));
	clipper->setPosition(Vec2(left, 0));
	addChild(clipper, 4);

	auto strings = CCDictionary::createWithContentsOfFile("Config/strings.xml");
	noticeLabel = BattleUI::label(((CCString *)strings->objectForKey("Notice"))->m_sString, 0, textY, 12, BattleUI::kText, 0);
	clipper->addChild(noticeLabel);
}

void StartMenu::onNewsBtn(Ref *sender)
{
#if CC_TARGET_PLATFORM == CC_PLATFORM_ANDROID

	// JniMethodInfo minfo;

	// bool isHave = JniHelper::getStaticMethodInfo(minfo, "net/zakume/game/NarutoSenki", "getInstance", "()Lnet/zakume/game/NarutoSenki;");
	// jobject jobj;
	// if (isHave)
	// {
	// 	jobj = minfo.env->CallStaticObjectMethod(minfo.classID, minfo.methodID);

	// 	isHave = JniHelper::getMethodInfo(minfo, "net/zakume/game/NarutoSenki", "openWebview", "()V");
	// 	if (isHave)
	// 	{
	// 		minfo.env->CallVoidMethod(jobj, minfo.methodID);
	// 	}
	// }

#endif
	showTip("ComingSoon");
}

void StartMenu::onTrainingBtn(Ref *sender)
{
	SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/confirm.ogg");
	onTrainingCallBack();
}

void StartMenu::onCreditsBtn(Ref *sender)
{
	SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/confirm.ogg");
	onCreditsCallBack();
}

// Exit is one tap away now, so it asks first
void StartMenu::onExitBtn(Ref *sender)
{
	if (exitLayer)
		return;
	SimpleAudioEngine::sharedEngine()->playEffect(EXIT_SOUND);

	const float x = winSize.width / 2, y = winSize.height / 2;
	exitLayer = Layer::create();
	exitLayer->addChild(LayerColor::create(ccc4(20, 8, 16, 170)));
	exitLayer->addChild(MenuUI::panel(x - 105, y - 45, 210, 90));
	exitLayer->addChild(BattleUI::label("Leave the game?", x, y + 20, 20, BattleUI::kText), 1);
	auto shield = MenuItem::create(); // the buttons behind can't be tapped
	shield->setContentSize(winSize);
	shield->setPosition(Vec2(x, y));
	auto yes_btn = MenuUI::button({"menu_level_on.png", nullptr, "Exit", 16, false, 0, 38}, x - 46, y - 18, this, menu_selector(StartMenu::onExitYes));
	auto no_btn = MenuUI::button({"menu_level.png", nullptr, "Stay", 16, false, 0, 38}, x + 46, y - 18, this, menu_selector(StartMenu::onExitNo));
	auto menu = Menu::create(yes_btn, no_btn, shield, nullptr);
	menu->setTouchPriority(kCCMenuHandlerPriority - 1);
	menu->setPosition(Vec2(0, 0));
	exitLayer->addChild(menu, 1);
	addChild(exitLayer, 700);
}

void StartMenu::onExitYes(Ref *sender)
{
	SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/confirm.ogg");
	onExitCallBack();
}

void StartMenu::onExitNo(Ref *sender)
{
	SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/cancel.ogg");
	exitLayer->removeFromParent();
	exitLayer = nullptr;
}

void StartMenu::onTrainingCallBack()
{
	// Enter game mode scene
	auto modeScene = Scene::create();
	auto gameModeLayer = GameModeLayer::create();
	modeScene->addChild(gameModeLayer);

	Director::sharedDirector()->replaceScene(TransitionFade::create(1.25f, modeScene));
}

void StartMenu::onCreditsCallBack()
{
	SimpleAudioEngine::sharedEngine()->stopBackgroundMusic();
	Scene *creditsScene = Scene::create();
	CreditsLayer *creditsLayer = CreditsLayer::create();
	creditsScene->addChild(creditsLayer);
	Director::sharedDirector()->replaceScene(TransitionFade::create(1.25f, creditsScene));
}

void StartMenu::keyBackClicked()
{
#if CC_TARGET_PLATFORM == CC_PLATFORM_ANDROID

	// JniMethodInfo minfo;
	// bool isHave = JniHelper::getStaticMethodInfo(minfo, "net/zakume/game/DialogUtils", "showTipDialog", "(Ljava/lang/String;Ljava/lang/String;)V");

	// if (isHave)
	// {
	// 	jstring jTitle = minfo.env->NewStringUTF("Exit Game");
	// 	jstring jMsg = minfo.env->NewStringUTF("Do you really want to exit?");
	// 	minfo.env->CallStaticVoidMethod(minfo.classID, minfo.methodID, jTitle, jMsg);
	// 	minfo.env->DeleteLocalRef(jTitle);
	// 	minfo.env->DeleteLocalRef(jMsg);
	// }
#else
	Director::sharedDirector()->end();
	exit(0);
#endif
}

void StartMenu::setCheats(int cheats)
{
	Cheats = cheats;
}

void StartMenu::onExitCallBack()
{
	keyBackClicked();
}
