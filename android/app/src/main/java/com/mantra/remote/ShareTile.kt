package com.mantra.remote

import android.app.PendingIntent
import android.content.Intent
import android.service.quicksettings.Tile
import android.service.quicksettings.TileService

/**
 * v73 (Marko, 20.12.2026: one phone on mobile data, the Mac works it through SHARE THIS PHONE, "way 1"): a Quick Settings
 * tile "Share phone". A tap when off opens the app straight into Android's "Start recording or casting?" question (one tap
 * on START, the app need not be found); a tap when on stops the share. Android asks that question at every start: no app
 * may skip it, so this is the shortest way there is.
 */
class ShareTile : TileService() {
    override fun onStartListening() { super.onStartListening(); show() }

    override fun onClick() {
        super.onClick()
        if (VncServer.on) { ScreenShareService.stop(this); qsTile?.let { it.state = Tile.STATE_INACTIVE; it.updateTile() }; return }
        val i = Intent(this, MainActivity::class.java).setAction(MainActivity.ACTION_SHARE).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        startActivityAndCollapse(PendingIntent.getActivity(this, 7, i, PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT))
    }

    private fun show() {
        val t = qsTile ?: return
        t.state = if (VncServer.on) Tile.STATE_ACTIVE else Tile.STATE_INACTIVE
        t.subtitle = if (VncServer.on) "port ${VncServer.PORT}" else "off"
        t.updateTile()
    }
}
