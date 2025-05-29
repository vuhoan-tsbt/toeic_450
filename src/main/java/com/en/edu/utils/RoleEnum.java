package com.en.edu.utils;



public class RoleEnum {

    public enum Role {
        STUDENT("STUDENT","STUDENT"),
        TEACHER("TEACHER","TEACHER"),
        PARENTS("PARENTS","PARENTS"),
        ADMIN("ADMIN","ADMIN"),
        SUPPORT("SUPPORT","SUPPORT");
        private final String code;
        private final String display;

        Role(String code, String display) {
            this.code = code;
            this.display = display;
        }

        public String getCode() {
            return code;
        }

        public String getDisplay() {
            return display;
        }
    }
}
