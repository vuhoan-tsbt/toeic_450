package com.en.edu.utils;

public class UserEnum {
    public enum Status {
        ACTIVE("ACTIVE"),
        WAIT_FOR_CONFIRMATION("WAIT_FOR_CONFIRMATION"),
        PENDING("PENDING"),
        DELETED("DELETED"),
        BLOCKED("BLOCKED");

        private final String code;

        Status(String code) {
            this.code = code;
        }

        public String getCode() {
            return code;
        }
    }
}
