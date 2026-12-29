# iOS (arm64) build. Use ./build_ios.sh, or the "iOS IPA" GitHub Actions workflow.
cmake_minimum_required(VERSION 3.20)
project(NarutoSenki C CXX OBJC OBJCXX)
get_filename_component(ROOT ${CMAKE_CURRENT_SOURCE_DIR}/../../.. ABSOLUTE)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_OBJCXX_STANDARD 20)
set(CMAKE_CXX_EXTENSIONS ON)

set(COCOS_SRC
  ${ROOT}/cocos2dx/actions/CCAction.cpp
  ${ROOT}/cocos2dx/actions/CCActionCamera.cpp
  ${ROOT}/cocos2dx/actions/CCActionEase.cpp
  ${ROOT}/cocos2dx/actions/CCActionGrid.cpp
  ${ROOT}/cocos2dx/actions/CCActionGrid3D.cpp
  ${ROOT}/cocos2dx/actions/CCActionInstant.cpp
  ${ROOT}/cocos2dx/actions/CCActionInterval.cpp
  ${ROOT}/cocos2dx/actions/CCActionManager.cpp
  ${ROOT}/cocos2dx/actions/CCActionPageTurn3D.cpp
  ${ROOT}/cocos2dx/actions/CCActionProgressTimer.cpp
  ${ROOT}/cocos2dx/actions/CCActionTiledGrid.cpp
  ${ROOT}/cocos2dx/actions/CCActionCatmullRom.cpp
  ${ROOT}/cocos2dx/actions/CCActionTween.cpp
  ${ROOT}/cocos2dx/base/CCValue.cpp
  ${ROOT}/cocos2dx/base_nodes/CCAtlasNode.cpp
  ${ROOT}/cocos2dx/base_nodes/CCNode.cpp
  ${ROOT}/cocos2dx/cocoa/CCAffineTransform.cpp
  ${ROOT}/cocos2dx/cocoa/CCAutoreleasePool.cpp
  ${ROOT}/cocos2dx/cocoa/CCGeometry.cpp
  ${ROOT}/cocos2dx/cocoa/CCNS.cpp
  ${ROOT}/cocos2dx/cocoa/CCObject.cpp
  ${ROOT}/cocos2dx/cocoa/CCSet.cpp
  ${ROOT}/cocos2dx/cocoa/CCZone.cpp
  ${ROOT}/cocos2dx/cocoa/CCArray.cpp
  ${ROOT}/cocos2dx/cocoa/CCDictionary.cpp
  ${ROOT}/cocos2dx/cocoa/CCString.cpp
  ${ROOT}/cocos2dx/cocoa/CCDataVisitor.cpp
  ${ROOT}/cocos2dx/draw_nodes/CCDrawingPrimitives.cpp
  ${ROOT}/cocos2dx/draw_nodes/CCDrawNode.cpp
  ${ROOT}/cocos2dx/effects/CCGrabber.cpp
  ${ROOT}/cocos2dx/effects/CCGrid.cpp
  ${ROOT}/cocos2dx/keypad_dispatcher/CCKeypadDelegate.cpp
  ${ROOT}/cocos2dx/keypad_dispatcher/CCKeypadDispatcher.cpp
  ${ROOT}/cocos2dx/label_nodes/CCLabelAtlas.cpp
  ${ROOT}/cocos2dx/label_nodes/CCLabelBMFont.cpp
  ${ROOT}/cocos2dx/label_nodes/CCLabelTTF.cpp
  ${ROOT}/cocos2dx/layers_scenes_transitions_nodes/CCLayer.cpp
  ${ROOT}/cocos2dx/layers_scenes_transitions_nodes/CCScene.cpp
  ${ROOT}/cocos2dx/layers_scenes_transitions_nodes/CCTransition.cpp
  ${ROOT}/cocos2dx/layers_scenes_transitions_nodes/CCTransitionPageTurn.cpp
  ${ROOT}/cocos2dx/layers_scenes_transitions_nodes/CCTransitionProgress.cpp
  ${ROOT}/cocos2dx/menu_nodes/CCMenu.cpp
  ${ROOT}/cocos2dx/menu_nodes/CCMenuItem.cpp
  ${ROOT}/cocos2dx/misc_nodes/CCMotionStreak.cpp
  ${ROOT}/cocos2dx/misc_nodes/CCProgressTimer.cpp
  ${ROOT}/cocos2dx/misc_nodes/CCClippingNode.cpp
  ${ROOT}/cocos2dx/misc_nodes/CCRenderTexture.cpp
  ${ROOT}/cocos2dx/particle_nodes/CCParticleExamples.cpp
  ${ROOT}/cocos2dx/particle_nodes/CCParticleSystem.cpp
  ${ROOT}/cocos2dx/particle_nodes/CCParticleSystemQuad.cpp
  ${ROOT}/cocos2dx/particle_nodes/CCParticleBatchNode.cpp
  ${ROOT}/cocos2dx/platform/CCSAXParser.cpp
  ${ROOT}/cocos2dx/platform/CCThread.cpp
  ${ROOT}/cocos2dx/platform/platform.cpp
  ${ROOT}/cocos2dx/platform/CCImageCommonWebp.cpp
  ${ROOT}/cocos2dx/platform/CCEGLViewProtocol.cpp
  ${ROOT}/cocos2dx/platform/CCFileUtils.cpp
  ${ROOT}/cocos2dx/script_support/CCScriptSupport.cpp
  ${ROOT}/cocos2dx/sprite_nodes/CCAnimation.cpp
  ${ROOT}/cocos2dx/sprite_nodes/CCAnimationCache.cpp
  ${ROOT}/cocos2dx/sprite_nodes/CCSprite.cpp
  ${ROOT}/cocos2dx/sprite_nodes/CCSpriteBatchNode.cpp
  ${ROOT}/cocos2dx/sprite_nodes/CCSpriteFrame.cpp
  ${ROOT}/cocos2dx/sprite_nodes/CCSpriteFrameCache.cpp
  ${ROOT}/cocos2dx/support/ccUTF8.cpp
  ${ROOT}/cocos2dx/support/CCPointExtension.cpp
  ${ROOT}/cocos2dx/support/CCProfiling.cpp
  ${ROOT}/cocos2dx/support/user_default/CCUserDefault.cpp
  ${ROOT}/cocos2dx/support/TransformUtils.cpp
  ${ROOT}/cocos2dx/support/base64.cpp
  ${ROOT}/cocos2dx/support/ccUtils.cpp
  ${ROOT}/cocos2dx/support/CCVertex.cpp
  ${ROOT}/cocos2dx/support/CCNotificationCenter.cpp
  ${ROOT}/cocos2dx/support/image_support/TGAlib.cpp
  ${ROOT}/cocos2dx/support/tinyxml2/tinyxml2.cpp
  ${ROOT}/cocos2dx/support/zip_support/ZipUtils.cpp
  ${ROOT}/cocos2dx/support/zip_support/ioapi.cpp
  ${ROOT}/cocos2dx/support/zip_support/unzip.cpp
  ${ROOT}/cocos2dx/support/data_support/ccCArray.cpp
  ${ROOT}/cocos2dx/support/component/CCComponent.cpp
  ${ROOT}/cocos2dx/support/component/CCComponentContainer.cpp
  ${ROOT}/cocos2dx/text_input_node/CCIMEDispatcher.cpp
  ${ROOT}/cocos2dx/text_input_node/CCTextFieldTTF.cpp
  ${ROOT}/cocos2dx/textures/CCTexture2D.cpp
  ${ROOT}/cocos2dx/textures/CCTextureAtlas.cpp
  ${ROOT}/cocos2dx/textures/CCTextureCache.cpp
  ${ROOT}/cocos2dx/textures/CCTextureETC.cpp
  ${ROOT}/cocos2dx/textures/CCTexturePVR.cpp
  ${ROOT}/cocos2dx/tilemap_parallax_nodes/CCParallaxNode.cpp
  ${ROOT}/cocos2dx/tilemap_parallax_nodes/CCTMXLayer.cpp
  ${ROOT}/cocos2dx/tilemap_parallax_nodes/CCTMXObjectGroup.cpp
  ${ROOT}/cocos2dx/tilemap_parallax_nodes/CCTMXTiledMap.cpp
  ${ROOT}/cocos2dx/tilemap_parallax_nodes/CCTMXXMLParser.cpp
  ${ROOT}/cocos2dx/tilemap_parallax_nodes/CCTileMapAtlas.cpp
  ${ROOT}/cocos2dx/touch_dispatcher/CCTouchDispatcher.cpp
  ${ROOT}/cocos2dx/touch_dispatcher/CCTouchHandler.cpp
  ${ROOT}/cocos2dx/touch_dispatcher/CCTouch.cpp
  ${ROOT}/cocos2dx/shaders/CCGLProgram.cpp
  ${ROOT}/cocos2dx/shaders/ccGLStateCache.cpp
  ${ROOT}/cocos2dx/shaders/CCShaderCache.cpp
  ${ROOT}/cocos2dx/shaders/ccShaders.cpp
  ${ROOT}/cocos2dx/kazmath/src/aabb.c
  ${ROOT}/cocos2dx/kazmath/src/plane.c
  ${ROOT}/cocos2dx/kazmath/src/vec2.c
  ${ROOT}/cocos2dx/kazmath/src/mat3.c
  ${ROOT}/cocos2dx/kazmath/src/quaternion.c
  ${ROOT}/cocos2dx/kazmath/src/vec3.c
  ${ROOT}/cocos2dx/kazmath/src/mat4.c
  ${ROOT}/cocos2dx/kazmath/src/ray2.c
  ${ROOT}/cocos2dx/kazmath/src/vec4.c
  ${ROOT}/cocos2dx/kazmath/src/neon_matrix_impl.c
  ${ROOT}/cocos2dx/kazmath/src/utility.c
  ${ROOT}/cocos2dx/kazmath/src/GL/mat4stack.c
  ${ROOT}/cocos2dx/kazmath/src/GL/matrix.c
  ${ROOT}/cocos2dx/CCCamera.cpp
  ${ROOT}/cocos2dx/CCConfiguration.cpp
  ${ROOT}/cocos2dx/CCDirector.cpp
  ${ROOT}/cocos2dx/CCScheduler.cpp
  ${ROOT}/cocos2dx/ccFPSImages.c
  ${ROOT}/cocos2dx/cocos2d.cpp
)
set(EXT_SRC
  ${ROOT}/extensions/GUI/CCScrollView/CCScrollView.cpp
  ${ROOT}/extensions/GUI/CCScrollView/CCSorting.cpp
  ${ROOT}/extensions/GUI/CCScrollView/CCTableView.cpp
  ${ROOT}/extensions/GUI/CCScrollView/CCTableViewCell.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCControlButton.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCControlColourPicker.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCControl.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCControlHuePicker.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCControlSaturationBrightnessPicker.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCControlSlider.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCControlSwitch.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCControlUtils.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCInvocation.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCScale9Sprite.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCControlPotentiometer.cpp
  ${ROOT}/extensions/GUI/CCControlExtension/CCControlStepper.cpp
  ${ROOT}/extensions/GUI/CCEditBox/CCEditBox.cpp
  ${ROOT}/extensions/CocoStudio/Armature/CCArmature.cpp
  ${ROOT}/extensions/CocoStudio/Armature/CCBone.cpp
  ${ROOT}/extensions/CocoStudio/Armature/animation/CCArmatureAnimation.cpp
  ${ROOT}/extensions/CocoStudio/Armature/animation/CCProcessBase.cpp
  ${ROOT}/extensions/CocoStudio/Armature/animation/CCTween.cpp
  ${ROOT}/extensions/CocoStudio/Armature/datas/CCDatas.cpp
  ${ROOT}/extensions/CocoStudio/Armature/display/CCBatchNode.cpp
  ${ROOT}/extensions/CocoStudio/Armature/display/CCDecorativeDisplay.cpp
  ${ROOT}/extensions/CocoStudio/Armature/display/CCDisplayFactory.cpp
  ${ROOT}/extensions/CocoStudio/Armature/display/CCDisplayManager.cpp
  ${ROOT}/extensions/CocoStudio/Armature/display/CCSkin.cpp
  ${ROOT}/extensions/CocoStudio/Armature/utils/CCArmatureDefine.cpp
  ${ROOT}/extensions/CocoStudio/Armature/utils/CCArmatureDataManager.cpp
  ${ROOT}/extensions/CocoStudio/Armature/utils/CCSpriteFrameCacheHelper.cpp
  ${ROOT}/extensions/CocoStudio/Armature/utils/CCTransformHelp.cpp
  ${ROOT}/extensions/CocoStudio/Armature/utils/CCTweenFunction.cpp
  ${ROOT}/extensions/CocoStudio/Armature/utils/CCUtilMath.cpp
  ${ROOT}/extensions/CocoStudio/GUI/BaseClasses/UIWidget.cpp
  ${ROOT}/extensions/CocoStudio/GUI/Layouts/UILayout.cpp
  ${ROOT}/extensions/CocoStudio/GUI/Layouts/UILayoutParameter.cpp
  ${ROOT}/extensions/CocoStudio/GUI/Layouts/UILayoutDefine.cpp
  ${ROOT}/extensions/CocoStudio/GUI/System/CocosGUI.cpp
  ${ROOT}/extensions/CocoStudio/GUI/System/UIHelper.cpp
  ${ROOT}/extensions/CocoStudio/GUI/System/UITouchGroup.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/ScrollWidget/UIListView.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/ScrollWidget/UIPageView.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/ScrollWidget/UIScrollView.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/UIButton.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/UICheckBox.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/UIImageView.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/UILabel.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/UILabelAtlas.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/UILabelBMFont.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/UILoadingBar.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/UISlider.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/UITextField.cpp
  ${ROOT}/extensions/CocoStudio/GUI/UIWidgets/UIRichText.cpp
)
set(LUA_SRC
  ${ROOT}/scripting/lua/tolua/tolua_event.c
  ${ROOT}/scripting/lua/tolua/tolua_is.c
  ${ROOT}/scripting/lua/tolua/tolua_map.c
  ${ROOT}/scripting/lua/tolua/tolua_push.c
  ${ROOT}/scripting/lua/tolua/tolua_to.c
  ${ROOT}/scripting/lua/cocos2dx_support/tolua_fix.c
  ${ROOT}/scripting/lua/cocos2dx_support/CCLuaBridge.cpp
  ${ROOT}/scripting/lua/cocos2dx_support/CCLuaEngine.cpp
  ${ROOT}/scripting/lua/cocos2dx_support/CCLuaStack.cpp
  ${ROOT}/scripting/lua/cocos2dx_support/CCLuaValue.cpp
  ${ROOT}/scripting/lua/cocos2dx_support/Cocos2dxLuaLoader.cpp
  ${ROOT}/scripting/lua/cocos2dx_support/LuaCocos2d.cpp
  ${ROOT}/scripting/lua/cocos2dx_support/LuaCocoStudio.cpp
  ${ROOT}/scripting/lua/cocos2dx_support/lua_cocos2dx_manual.cpp
  ${ROOT}/scripting/lua/cocos2dx_support/lua_cocos2dx_extensions_manual.cpp
  ${ROOT}/scripting/lua/cocos2dx_support/lua_cocos2dx_cocostudio_manual.cpp
  ${ROOT}/scripting/lua/xxtea/xxtea.cpp
)
set(GAME_SRC
  ${ROOT}/projects/NarutoSenki/Classes/AppDelegate.cpp
  ${ROOT}/projects/NarutoSenki/Classes/ActionButton.cpp
  ${ROOT}/projects/NarutoSenki/Classes/CharacterBase.cpp
  ${ROOT}/projects/NarutoSenki/Classes/BGLayer.cpp
  ${ROOT}/projects/NarutoSenki/Classes/CreditsLayer.cpp
  ${ROOT}/projects/NarutoSenki/Classes/Effect.cpp
  ${ROOT}/projects/NarutoSenki/Classes/Element.cpp
  ${ROOT}/projects/NarutoSenki/Classes/GameLayer.cpp
  ${ROOT}/projects/NarutoSenki/Classes/GameOver.cpp
  ${ROOT}/projects/NarutoSenki/Classes/GameScene.cpp
  ${ROOT}/projects/NarutoSenki/Classes/GearLayer.cpp
  ${ROOT}/projects/NarutoSenki/Classes/HPBar.cpp
  ${ROOT}/projects/NarutoSenki/Classes/HudLayer.cpp
  ${ROOT}/projects/NarutoSenki/Classes/JoyStick.cpp
  ${ROOT}/projects/NarutoSenki/Classes/LoadLayer.cpp
  ${ROOT}/projects/NarutoSenki/Classes/PauseLayer.cpp
  ${ROOT}/projects/NarutoSenki/Classes/SelectLayer.cpp
  ${ROOT}/projects/NarutoSenki/Classes/StartMenu.cpp
  ${ROOT}/projects/NarutoSenki/Classes/UI/GameModeLayer.cpp
  ${ROOT}/projects/NarutoSenki/Classes/MyUtils/CCScrewLayer.cpp
  ${ROOT}/projects/NarutoSenki/Classes/MyUtils/CCShake.cpp
  ${ROOT}/projects/NarutoSenki/Classes/MyUtils/CCStrokeLabel.cpp
  ${ROOT}/projects/NarutoSenki/Classes/MyUtils/KTools.cpp
  ${ROOT}/projects/NarutoSenki/Classes/MyUtils/MD5ChecksumDefines.cpp
)

file(GLOB IOS_SRC
  ${ROOT}/cocos2dx/platform/ios/*.mm ${ROOT}/cocos2dx/platform/ios/*.m ${ROOT}/cocos2dx/platform/ios/*.cpp
  ${ROOT}/cocos2dx/platform/ios/Simulation/*.m
  ${ROOT}/CocosDenshion/ios/*.mm ${ROOT}/CocosDenshion/ios/*.m
  ${ROOT}/cocos2dx/support/user_default/CCUserDefault.mm
  ${ROOT}/extensions/GUI/CCEditBox/CCEditBoxImplIOS.mm
  ${ROOT}/scripting/lua/cocos2dx_support/platform/ios/*.mm
  ${CMAKE_CURRENT_SOURCE_DIR}/*.mm ${CMAKE_CURRENT_SOURCE_DIR}/*.m)

add_executable(NarutoSenki ${COCOS_SRC} ${EXT_SRC} ${LUA_SRC} ${GAME_SRC} ${IOS_SRC})

target_include_directories(NarutoSenki PRIVATE
  ${ROOT}/cocos2dx/platform ${ROOT}/cocos2dx/touch_dispatcher ${ROOT}/cocos2dx/text_input_node
  ${ROOT}/cocos2dx/support ${ROOT}/cocos2dx/textures ${ROOT}/cocos2dx/shaders
  ${ROOT}/cocos2dx ${ROOT}/cocos2dx/cocoa ${ROOT}/cocos2dx/include ${ROOT}/cocos2dx/kazmath/include
  ${ROOT}/cocos2dx/platform/ios ${ROOT}/cocos2dx/platform/ios/Simulation
  ${ROOT}/cocos2dx/platform/third_party/ios ${ROOT}/cocos2dx/platform/third_party/ios/webp
  ${ROOT}/CocosDenshion/include ${ROOT}/CocosDenshion/ios
  ${ROOT}/extensions ${ROOT}/extensions/GUI/CCControlExtension ${ROOT}/extensions/GUI/CCEditBox
  ${ROOT}/extensions/CocoStudio/Armature ${ROOT}/extensions/CocoStudio/GUI
  ${ROOT}/external
  ${ROOT}/scripting/lua ${ROOT}/scripting/lua/tolua ${ROOT}/scripting/lua/xxtea
  ${ROOT}/scripting/lua/cocos2dx_support ${LUAJIT_DIR}/src
  ${ROOT}/projects/NarutoSenki ${ROOT}/projects/NarutoSenki/Classes ${ROOT}/projects/NarutoSenki/Classes/Core)

# COCOS2D_DEBUG=1 keeps the engine's console log in test builds; NDEBUG stops asserts aborting.
target_compile_definitions(NarutoSenki PRIVATE CC_TARGET_OS_IPHONE USE_FILE32API NDEBUG COCOS2D_DEBUG=1 GLES_SILENCE_DEPRECATION)
target_compile_options(NarutoSenki PRIVATE -w -fno-objc-arc
  $<$<COMPILE_LANGUAGE:OBJC,OBJCXX>:-include${CMAKE_CURRENT_SOURCE_DIR}/Prefix.pch>)

foreach(fw UIKit Foundation CoreFoundation CoreGraphics CoreText QuartzCore OpenGLES OpenAL AudioToolbox AVFoundation CoreMotion Security SystemConfiguration)
  target_link_libraries(NarutoSenki PRIVATE "-framework ${fw}")
endforeach()
target_link_libraries(NarutoSenki PRIVATE
  ${LUAJIT_DIR}/src/libluajit.a ${ROOT}/cocos2dx/platform/third_party/ios/libraries/libwebp.a
  -lz -lsqlite3 -liconv -lxml2)
