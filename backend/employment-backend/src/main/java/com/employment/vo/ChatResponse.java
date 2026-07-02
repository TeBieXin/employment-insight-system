package com.employment.vo;

import lombok.Data;

@Data
public class ChatResponse {
    private String reply;      // AI 的回复
    private Long timestamp;    // 时间戳

    public ChatResponse(String reply) {
        this.reply = reply;
        this.timestamp = System.currentTimeMillis();
    }
}