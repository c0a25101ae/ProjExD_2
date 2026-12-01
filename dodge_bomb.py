import time
import os
import random
import sys
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0 ,+5),
    pg.K_LEFT: (-5 ,0),
    pg.K_RIGHT: (+5 ,0),
    }
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRect or 爆弾Rect（Surfaceじゃないよ）
    戻り値：タプル（横方向判定結果、縦方向判定結果）
    画面内ならTrue、画面外ならFalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向のはみ出し判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 縦方向のはみ出し判定
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー画面を5秒間表示
    引数：スクリーンSurface
    戻り値：なし
    """
    go_img = pg.Surface((WIDTH, HEIGHT))
    go_img.fill((0, 0, 0))
    go_img.set_alpha(180)  # 半透明にする
    font = pg.font.Font(None, 80)
    txt = font.render("Game Over", True, (255, 255, 255))
    screen.blit(go_img, (0, 0))
    screen.blit(txt, [400, 300])  # 「Game Over」を表示
    cry_kk = pg.image.load("fig/8.png")  # 泣いているこうかとんの読み込み
    screen.blit(cry_kk, (340, 290))  # 左側こうかとん
    screen.blit(cry_kk, (720, 290))  # 右側こうかとん
    pg.display.update()
    time.sleep(5)  # ゲームオーバー画面を5秒間表示


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    10段階の大きさの爆弾Surfaceと加速倍率を生成する
    引数：なし
    戻り値：タプル（爆弾Surfaceのリスト、加速倍率のリスト）
    """
    bb_imgs = []  # 爆弾Surfaceを格納する空のリスト
    for r in range(1, 11):  # 10段階繰り返す
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)  # 赤い円の描画
        bb_img.set_colorkey((0, 0, 0))  # 黒い部分の透過
        bb_imgs.append(bb_img)  # 生成した爆弾Surfaceをリストに追加
    bb_accs = [a for a in range(1, 11)]  # リストを生成
    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動方向に対応したこうかとんSurfaceの辞書を生成する
    引数：なし
    戻り値：移動量タプルをキーとするSurfaceの辞書
    """
    kk_img = pg.image.load("fig/3.png")  # 画像の読み込み
    kk_flip = pg.transform.flip(kk_img, True, False)  # 左右反転

    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img, 0, 0.9),  # 停止
        (-5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),  # 左
        (-5, -5): pg.transform.rotozoom(kk_img, -45, 0.9),  # 左上
        (0, -5): pg.transform.rotozoom(kk_img, -90, 0.9),  # 上
        (5, -5): pg.transform.rotozoom(kk_flip, 45, 0.9),  # 右上
        (5, 0): pg.transform.rotozoom(kk_flip, 0, 0.9),  # 右
        (5, 5): pg.transform.rotozoom(kk_flip, -45, 0.9),  # 右下
        (0, 5): pg.transform.rotozoom(kk_img, 90, 0.9),  # 下
        (-5, 5): pg.transform.rotozoom(kk_img, 45, 0.9),  # 左下
    }

    return kk_dict  # 移動方向と画像の対応辞書を返す


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))  # 空のSurfaceを描く
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 赤い円の描画
    bb_img.set_colorkey((0, 0, 0))  # 黒部分の透過
    bb_rct = bb_img.get_rect()  # 爆弾Rectの取得
    bb_rct.centerx = random.randint(0, WIDTH)  # 爆弾の初期横座標
    bb_rct.centery = random.randint(0, HEIGHT)  # 爆弾の初期縦座標
    vx, vy = +5, +5  # 爆弾の速度
    clock = pg.time.Clock()
    tmr = 0
    bb_imgs, bb_accs = init_bb_imgs()
    kk_imgs = get_kk_imgs()  # get_kk_imgsの呼び出し
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

        if kk_rct.colliderect(bb_rct):  # こうかとんと爆弾がぶつかったら
            print("ゲームオーバー")
            gameover(screen)
            return  # ゲームオーバー
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]  # 横移動量
                sum_mv[1] += mv[1]  # 盾移動量
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):  # 横か縦かどちらかがはみ出ていたら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 更新前の位置に戻す
        kk_img = kk_imgs[tuple(sum_mv)]  # 移動方向に対応する画像を取得
        kk_rct = kk_img.get_rect(center=kk_rct.center)  # 画像の大きさに合わせてRectを更新
        screen.blit(kk_img, kk_rct)  # こうかとんを描画
        avx = vx*bb_accs[min(tmr//500, 9)]
        avy = vy*bb_accs[min(tmr//500, 9)]
        bb_img = bb_imgs[min(tmr//500, 9)]
        center = bb_rct.center
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        bb_rct.center = center
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        if not yoko:  # 横方向にはみ出ていたら
            vx *= -1  # xの符号を反転させる
        if not tate:  # 縦方向にはみ出ていたら
            vy *= -1  # yの符号を反転させる
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
